from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Profile

LOGIN = '/accounts/login/'

# Production serves hashed static files from a manifest built by collectstatic;
# tests render templates without that step, so use the plain storage there.
PLAIN_STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}


def make_profile(chip='40071', role=Profile.ROLE_MEMBER, active=True):
    user = User(username=f'chip{chip}')
    user.set_unusable_password()
    user.save()
    return Profile.objects.create(user=user, chip_number=chip, display_name=f'User {chip}',
                                  role=role, is_active_chip=active)


@override_settings(STORAGES=PLAIN_STORAGES)
class ChipLoginTests(TestCase):
    def test_chip_number_alone_signs_in(self):
        profile = make_profile('40071')
        r = self.client.post(LOGIN, {'chip_number': '40071'})
        self.assertRedirects(r, reverse('core:hub'), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session['_auth_user_id']), profile.user_id)

    def test_login_page_asks_for_the_chip_number_only(self):
        r = self.client.get(LOGIN)
        self.assertContains(r, 'name="chip_number"')
        self.assertNotContains(r, 'type="password"')
        self.assertNotContains(r, 'auth_code')

    def test_unknown_chip_is_rejected(self):
        r = self.client.post(LOGIN, {'chip_number': '99999'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_empty_chip_is_rejected(self):
        self.client.post(LOGIN, {'chip_number': ''})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_inactive_chip_is_rejected(self):
        make_profile('111', active=False)
        self.client.post(LOGIN, {'chip_number': '111'})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_next_redirect_is_same_site_only(self):
        make_profile('40071')
        r = self.client.post(LOGIN, {'chip_number': '40071', 'next': 'https://evil.example/phish'})
        self.assertRedirects(r, reverse('core:hub'), fetch_redirect_response=False)

    def test_next_to_a_local_page_is_followed(self):
        make_profile('40071')
        r = self.client.post(LOGIN, {'chip_number': '40071', 'next': '/inno-session-lab/'})
        self.assertRedirects(r, '/inno-session-lab/', fetch_redirect_response=False)


@override_settings(STORAGES=PLAIN_STORAGES)
class UsersPanelTests(TestCase):
    def setUp(self):
        make_profile('21012', role=Profile.ROLE_ADMIN)
        self.client.post(LOGIN, {'chip_number': '21012'})

    def test_users_page_has_a_way_back_to_the_processes_hub(self):
        for url in (reverse('accounts:user_list'), reverse('accounts:user_create')):
            r = self.client.get(url)
            self.assertContains(r, f'<a href="{reverse("core:hub")}">← Procesy</a>', html=True)
        self.assertNotContains(self.client.get(reverse('core:hub')), '← Procesy')

    def test_there_is_no_authorization_code_anywhere_in_the_panel(self):
        page = self.client.get(reverse('accounts:user_list'))
        self.assertNotContains(page, 'Kod autoryzacyjny')
        self.assertNotContains(page, 'Resetuj kod')

    def test_admin_can_create_a_user_with_the_innosession_role(self):
        r = self.client.post(reverse('accounts:user_create'), {
            'display_name': 'Ewa Inno', 'chip_number': '55555', 'role': 'innosession', 'is_active_chip': 'on'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Profile.objects.get(chip_number='55555').role, Profile.ROLE_INNOSESSION)
        self.assertContains(self.client.get(reverse('accounts:user_list')), 'Innosession')

    def test_a_new_user_can_sign_in_with_the_chip_straight_away(self):
        self.client.post(reverse('accounts:user_create'), {
            'display_name': 'Nowy', 'chip_number': '66666', 'role': 'member', 'is_active_chip': 'on'})
        other = self.client_class()
        r = other.post(LOGIN, {'chip_number': '66666'})
        self.assertRedirects(r, reverse('core:hub'), fetch_redirect_response=False)
