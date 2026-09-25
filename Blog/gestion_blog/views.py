from django.forms import BaseModelForm
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from .forms import ChampsUser, CommentForm, ChampsCreateArticle,ChampsUpdateArticle,ChampsUpdateUser
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, FormView, DeleteView
from .models import Articles,Comment
from django.urls import reverse
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import render




def index(request):
    # Rendre login.html directement affichait la page sans formulaire :
    # on redirige vers la vraie vue (ou l'accueil si déjà connecté).
    if request.user.is_authenticated:
        return redirect('homeUser')
    return redirect('login')
# Create your views here.

# Cette classe permet l'inscription d'un utilisateur en utilisant le
# model User de Django et l'attribut form_class qui recupère les champs 
class SignUpView(CreateView):
    model = User
    form_class = ChampsUser
    template_name = 'gestion_blog/signUp.html'
    success_url = reverse_lazy('login')


# Cette classe HomeUserView renvoi la page d'accueil de l'utilisateur qui s'est connecté
# HomeUserView hérite de la classe LoginRequiredMixin pour que cette page soit seulement accessible
# aux utilisateurs authentifiés:
class HomeUserView(LoginRequiredMixin, ListView):
    
    model = Articles
    template_name = 'gestion_blog/homeUser.html'
    context_object_name = 'articles'  # Renommé de "articles" à "articles" pour refléter une liste d'articles

    # La fonction get_context_data ajoute le formulaire CommentForm() qui contient  un champs nommé 'content' au contexte 
    # de la vue HomeUserView, ce qui signifie qu'on nous pourrons y accéder dans notre modèle de vue
    def get_context_data(self, **kwargs):  
        #cette ligne est souvent utilisée pour hériter du contexte de la classe parente,
        # puis y ajouter des données spécifiques à la classe enfant avant de renvoyer le contexte final.
        # **kwargs permet de recuperer un nombre variable d'arguments de mots-clés de la classe parente.
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context
    


# Cette classe permet la creation d'articles
class CreateArticleView(LoginRequiredMixin,CreateView):
    model = Articles
    template_name = "gestion_blog/createArticle.html"
    form_class=ChampsCreateArticle
    success_url = reverse_lazy('homeUser')

    # Cette methode permet lors de la creation d'un article, d'enrégistrer 
    # en meme temps l'auteur qui crée l'article.
    def form_valid(self, form):
        # form.instance.publication_date= timezone.now()
        form.instance.author = self.request.user
        return super().form_valid(form)


# La classe PageUpdateOrDelete liste tous les articles postés par un utilisateur
# et permet à ce dernier de les modifier ou de les supprimer
class PageUpdateOrDelete(LoginRequiredMixin, ListView):
    model = Articles
    template_name = 'gestion_blog/pageUpdateOrDelete.html'
    context_object_name = 'articles'  # Renommé de "articles" à "articles" pour refléter une liste d'articles

    # Ne renvoie que les articles de l'utilisateur connecté, pour ne jamais
    # exposer les articles des autres, même indirectement.
    def get_queryset(self):
        return Articles.objects.filter(author=self.request.user)


# Cette classe permet de modifier un article
class UpdateArticleView(LoginRequiredMixin, UpdateView):
    model = Articles
    form_class=ChampsUpdateArticle
    template_name = "gestion_blog/updateArticle.html"
    success_url = reverse_lazy('pageUpdateOrDelete')

    # Restreint les articles modifiables à ceux de l'utilisateur connecté.
    # Sans ça, changer l'id dans l'URL permettait de modifier l'article
    # de n'importe qui (faille IDOR).
    def get_queryset(self):
        return Articles.objects.filter(author=self.request.user)


# Cette classe permet la mis à jour d'un utilisateur
class UpdateUser(LoginRequiredMixin, UpdateView):
    model=User
    form_class=ChampsUpdateUser
    template_name="gestion_blog/updateUser.html"
    success_url=reverse_lazy('homeUser')

    # Un utilisateur ne doit pouvoir modifier que son propre compte.
    # Sans ça, changer l'id dans l'URL /updateUser/<pk>/ permettait de
    # changer le mot de passe/email de n'importe quel compte (faille IDOR).
    def get_queryset(self):
        return User.objects.filter(pk=self.request.user.pk)

# Cette méthode est utilisée pour traiter un formulaire lorsqu'il est validé.
    def form_valid(self, form):

        # Cela sauvegarde le formulaire, mais avec l'argument commit=False, ce 
        # qui signifie que l'objet utilisateur (ou tout autre objet) n'est pas 
        # encore enregistré definitivement dans la base de données.
        user = form.save(commit=False)

        # Cela récupère le champ de mot de passe du formulaire via la méthode 
        # cleaned_data. Cela est généralement nécessaire car le mot de passe doit 
        # être traité séparément en raison de son hachage.
        password = form.cleaned_data.get('password')

        # Si l'utilisateur saisit un mot de passe, on le recupère avec la méthode 
        # set_password et on l'enregitre.
        if password:
            user.set_password(password)
        user.save()
        if password:
            update_session_auth_hash(self.request, user)  # Garantit que l'utilisateur reste connecté

        return super().form_valid(form)

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


# Cette classe permet de supprimer un article
class DeleteArticleView(LoginRequiredMixin, DeleteView):
    model = Articles
    template_name = "gestion_blog/deleteArticle.html"
    context_object_name = "article"
    success_url = reverse_lazy("pageUpdateOrDelete")

    # Idem: seul l'auteur d'un article peut le supprimer.
    def get_queryset(self):
        return Articles.objects.filter(author=self.request.user)



class CommentCreateView(LoginRequiredMixin, CreateView, ListView):
    model = Comment
    form_class = CommentForm
    template_name = 'gestion_blog/commentaire.html'
    context_object_name = "comments"

    def form_valid(self, form):
        form.instance.user_id = self.request.user.id

        # Le dictionnaire kwargs contient les valeurs des paramètres de l'URL.
        # get_object_or_404 renvoie une 404 propre si l'article n'existe pas
        # (au lieu d'une erreur 500 d'intégrité en base).
        form.instance.article = get_object_or_404(Articles, pk=self.kwargs['article_id'])
        return super().form_valid(form)

    def get_success_url(self):
        # Redirigez vers la page des commentaires pour l'article associé
        return reverse('commentCreate', kwargs={'article_id': self.kwargs['article_id']})
    
    # Cette methode permet de filtrer les commentaires en affichant ceux qui sont asociés 
    # à un article.
    def get_queryset(self):
        article_id = self.kwargs.get('article_id')
        return Comment.objects.filter(article_id=article_id)