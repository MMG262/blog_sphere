# forms.py
from django import forms
from django.conf import settings
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import Comment,Articles


# Formulaire de connexion personnalisé : mêmes règles que celui de Django,
# seuls les attributs des champs changent (placeholder + classe CSS) pour
# permettre un rendu moderne dans login.html.
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'auth-input-field',
            'placeholder': "Nom d'utilisateur",
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'auth-input-field',
            'placeholder': 'Mot de passe',
        })
    )


# le formulaire UserCreationForm fourni par Django inclut par
# défaut deux champs de mot de passe : password1 et password2 et un username
#mais on peut y ajouter d'autre champs pour la creation d'un utilisateur
class ChampsUser(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'auth-input-field', 'placeholder': 'Prénom'}))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'auth-input-field', 'placeholder': 'Nom'}))
    email = forms.EmailField(max_length=254, required=True, widget=forms.EmailInput(attrs={'class': 'auth-input-field', 'placeholder': 'Adresse email'}))
    # UserCreationForm déclare déjà password1/password2 avec son propre widget :
    # les redéfinir ici (plutôt que via Meta.widgets, qui est ignoré pour ces
    # deux champs) est nécessaire pour leur appliquer le style du formulaire.
    password1 = forms.CharField(
        label='Mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'auth-input-field', 'placeholder': 'Mot de passe', 'autocomplete': 'new-password'}),
        help_text=password_validation.password_validators_help_text_html(),
    )
    password2 = forms.CharField(
        label='Confirmer le mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'auth-input-field', 'placeholder': 'Confirmer le mot de passe', 'autocomplete': 'new-password'}),
        help_text='Entrez le même mot de passe que précédemment, pour vérification.',
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

        widgets = {
        'username': forms.TextInput(attrs={'class': 'auth-input-field', 'placeholder': "Nom d'utilisateur"}),
    }
    
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']

        widgets = {
        'content': forms.TextInput(attrs={'class': 'style-commentaire'}),
    }
        
class ChampsCreateArticle(forms.ModelForm):
    class Meta:
        model = Articles
        fields = ['title', 'content', 'Image_Or_Video']

        widgets = {
        'title': forms.TextInput(attrs={'class': 'style-commentaire'}),
        'content': forms.TextInput(attrs={'class': 'style-commentaire'}),

    }

    # Rejette les fichiers trop volumineux (l'extension est déjà vérifiée
    # par le validateur du modèle).
    def clean_Image_Or_Video(self):
        file = self.cleaned_data.get('Image_Or_Video')
        if file and file.size > settings.MAX_UPLOAD_SIZE:
            max_mb = settings.MAX_UPLOAD_SIZE // (1024 * 1024)
            raise forms.ValidationError(f"Le fichier dépasse la taille maximale autorisée ({max_mb} Mo).")
        return file

class ChampsUpdateArticle(forms.ModelForm):
    class Meta:
        model=Articles
        fields=['title','content']

        widgets ={
        'title': forms.TextInput(attrs={'class': 'style-commentaire'}),
        'content': forms.TextInput(attrs={'class': 'style-commentaire'}),   
        }

class ChampsUpdateUser(forms.ModelForm):
    # Champ volontairement hors Meta.fields : lié directement au modèle, il
    # écrasait le hash en base par le texte saisi et était obligatoire à
    # chaque modification du profil. Ici il est optionnel et validé par les
    # mêmes règles que l'inscription (AUTH_PASSWORD_VALIDATORS).
    password = forms.CharField(
        label='Nouveau mot de passe',
        required=False,
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'style-commentaire', 'autocomplete': 'new-password'}),
        help_text='Laisser vide pour conserver le mot de passe actuel.',
    )

    class Meta:
        model=User
        fields=['first_name','last_name','username','email']

        widgets ={
        'first_name': forms.TextInput(attrs={'class': 'style-commentaire'}),
        'last_name': forms.TextInput(attrs={'class': 'style-commentaire'}),
        'username': forms.TextInput(attrs={'class': 'style-commentaire'}),
        'email': forms.EmailInput(attrs={'class': 'style-commentaire'}),
        }

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            password_validation.validate_password(password, self.instance)
        return password



