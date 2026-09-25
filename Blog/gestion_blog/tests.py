from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Articles, Comment


class BaseTestCase(TestCase):
    password = 'Motdepasse-Solide-42'

    def setUp(self):
        self.alice = User.objects.create_user('alice', 'alice@example.com', self.password)
        self.bob = User.objects.create_user('bob', 'bob@example.com', self.password)
        self.article_alice = Articles.objects.create(
            title='Article de Alice', content='Contenu', author=self.alice,
        )

    def login(self, user):
        self.client.login(username=user.username, password=self.password)


class AuthenticationTests(BaseTestCase):

    def test_pages_protegees_redirigent_vers_login(self):
        for url in [reverse('homeUser'), reverse('createarticle'), reverse('pageUpdateOrDelete')]:
            response = self.client.get(url)
            self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_racine_redirige_vers_login(self):
        self.assertRedirects(self.client.get('/'), reverse('login'))

    def test_inscription_cree_un_utilisateur(self):
        response = self.client.post(reverse('signup'), {
            'username': 'carol', 'first_name': 'Carol', 'last_name': 'Doe',
            'email': 'carol@example.com',
            'password1': self.password, 'password2': self.password,
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='carol').exists())

    def test_deconnexion_en_post(self):
        self.login(self.alice)
        response = self.client.post(reverse('deconnexion'))
        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ArticleOwnershipTests(BaseTestCase):
    """Un utilisateur ne peut modifier ou supprimer que ses propres articles (IDOR)."""

    def test_auteur_peut_modifier_son_article(self):
        self.login(self.alice)
        self.client.post(reverse('update', args=[self.article_alice.pk]),
                         {'title': 'Nouveau titre', 'content': 'Nouveau contenu'})
        self.article_alice.refresh_from_db()
        self.assertEqual(self.article_alice.title, 'Nouveau titre')

    def test_autre_utilisateur_ne_peut_pas_modifier(self):
        self.login(self.bob)
        response = self.client.post(reverse('update', args=[self.article_alice.pk]),
                                    {'title': 'Pirate', 'content': 'Pirate'})
        self.assertEqual(response.status_code, 404)
        self.article_alice.refresh_from_db()
        self.assertEqual(self.article_alice.title, 'Article de Alice')

    def test_autre_utilisateur_ne_peut_pas_supprimer(self):
        self.login(self.bob)
        response = self.client.post(reverse('delete', args=[self.article_alice.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Articles.objects.filter(pk=self.article_alice.pk).exists())

    def test_page_edition_ne_liste_que_ses_articles(self):
        self.login(self.bob)
        response = self.client.get(reverse('pageUpdateOrDelete'))
        self.assertNotContains(response, 'Article de Alice')


class UserProfileTests(BaseTestCase):

    def profile_data(self, **overrides):
        data = {'first_name': 'Alice', 'last_name': 'Martin',
                'username': 'alice', 'email': 'alice@example.com', 'password': ''}
        data.update(overrides)
        return data

    def test_autre_utilisateur_ne_peut_pas_modifier_un_profil(self):
        self.login(self.bob)
        response = self.client.post(reverse('updateUser', args=[self.alice.pk]),
                                    self.profile_data(password='Pirate-Password-99'))
        self.assertEqual(response.status_code, 404)
        self.alice.refresh_from_db()
        self.assertTrue(self.alice.check_password(self.password))

    def test_modifier_profil_sans_mot_de_passe_le_conserve(self):
        self.login(self.alice)
        self.client.post(reverse('updateUser', args=[self.alice.pk]), self.profile_data())
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.last_name, 'Martin')
        self.assertTrue(self.alice.check_password(self.password))

    def test_nouveau_mot_de_passe_est_hashe_et_session_conservee(self):
        self.login(self.alice)
        self.client.post(reverse('updateUser', args=[self.alice.pk]),
                         self.profile_data(password='Nouveau-Secret-2024'))
        self.alice.refresh_from_db()
        self.assertTrue(self.alice.check_password('Nouveau-Secret-2024'))
        self.assertNotEqual(self.alice.password, 'Nouveau-Secret-2024')
        self.assertEqual(self.client.get(reverse('homeUser')).status_code, 200)

    def test_mot_de_passe_faible_refuse(self):
        self.login(self.alice)
        response = self.client.post(reverse('updateUser', args=[self.alice.pk]),
                                    self.profile_data(password='123'))
        self.assertEqual(response.status_code, 200)
        self.alice.refresh_from_db()
        self.assertTrue(self.alice.check_password(self.password))


class CommentTests(BaseTestCase):

    def test_commentaire_associe_a_l_utilisateur_connecte(self):
        self.login(self.bob)
        self.client.post(reverse('commentCreate', args=[self.article_alice.pk]), {'content': 'Bravo'})
        comment = Comment.objects.get()
        self.assertEqual(comment.user, self.bob)
        self.assertEqual(comment.article, self.article_alice)

    def test_commentaire_sur_article_inexistant_renvoie_404(self):
        self.login(self.bob)
        response = self.client.post(reverse('commentCreate', args=[9999]), {'content': 'Bravo'})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Comment.objects.exists())


@override_settings(MAX_UPLOAD_SIZE=1024)
class UploadValidationTests(BaseTestCase):

    def post_article(self, upload):
        self.login(self.alice)
        return self.client.post(reverse('createarticle'),
                                {'title': 'Titre', 'content': 'Contenu', 'Image_Or_Video': upload})

    def test_extension_non_autorisee_refusee(self):
        self.post_article(SimpleUploadedFile('script.html', b'<script>alert(1)</script>', 'text/html'))
        self.assertFalse(Articles.objects.filter(title='Titre').exists())

    def test_fichier_trop_volumineux_refuse(self):
        self.post_article(SimpleUploadedFile('photo.jpg', b'x' * 2048, 'image/jpeg'))
        self.assertFalse(Articles.objects.filter(title='Titre').exists())
