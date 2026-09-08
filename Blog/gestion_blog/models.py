from django.core.validators import FileExtensionValidator
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

# Create your models here.

# Creation du model User

# Le modèle d'utilisateur par défaut fourni par Django nommé User
# a pour attribut username, password, email, fisrt_name, last_name, is_active
# is_staff, is_superuser, date_joined(date de la creation du compte) etc...
# Donc il suffit juste de l'importer pour l'utiliser

# Extensions acceptées pour le champ Image_Or_Video : on n'accepte que des
# formats image/vidéo connus, jamais un type de fichier arbitraire.
ALLOWED_ARTICLE_FILE_EXTENSIONS = [
    'jpg', 'jpeg', 'png', 'gif', 'webp',
    'mp4', 'mov', 'avi', 'mkv',
]

# Creation du model Articles
class Articles(models.Model):

    title = models.CharField(max_length=200)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    publication_date = models.DateTimeField(default=timezone.now, null=True)
    Image_Or_Video = models.FileField(
        upload_to='article_image_or_video/',
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_ARTICLE_FILE_EXTENSIONS)],
    )
    comments = models.CharField(max_length=200)

    # cette methode permet d'afficher le titre de l'article au lieu de "Aticles Objects(id)" 
    # au niveau de l'interface de django. Elle transforme Articles Object(id) en une chaine
    def __str__(self):
        return self.title
    
    # Ce code est une methode qui génère l'URL de mise à jour (update) 
    # pour un objet Article donné en utilisant la fonction reverse de Django.
    # Cette methode prend un objet Article en paramètre et utilise la fonction reverse pour obtenir
    # l'URL associée à la vue update avec l'identifiant de l'article (article.pk) en tant qu'argument.
    # def get_update_url(article):
    #     return reverse('update', args=[article.pk])

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Articles, on_delete=models.CASCADE)
    content = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username
    
    







