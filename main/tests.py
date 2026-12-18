import allure
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from main.models import Constellation, Star, Planet


@allure.epic("Астрономический сервис")
@allure.parent_suite("Бэкенд тесты (Django REST API & Unit)")
@allure.suite("Модули бизнес-логики")
@allure.feature("Созвездия")
class ConstellationTests(TestCase):
    def setUp(self):
        self.constellation = Constellation.objects.create(
            name="Орион", latin_name="Orion"
        )

    @allure.title("Подсчет общего числа звезд в созвездии")
    def test_stars_count(self):
        Star.objects.create(
            name="Звезда 1", constellation=self.constellation,
            spectral_class="ВОТ", distance_light_years=548.0
        )
        Star.objects.create(
            name="Звезда 3", constellation=self.constellation,
            spectral_class="ОХ", distance_light_years=860.0
        )

        self.assertEqual(self.constellation.stars_count, 2)

    @allure.title("Подсчет звезд, видимых невооруженным глазом")
    def test_visible_stars_count(self):
        Star.objects.create(
            name="Звезда", constellation=self.constellation,
            spectral_class="ВОТ", distance_light_years=548.0,
            is_visible_naked_eye=True
        )
        Star.objects.create(
            name="Точность", constellation=self.constellation,
            spectral_class="0", distance_light_years=2000.0,
            is_visible_naked_eye=False
        )

        self.assertEqual(self.constellation.visible_stars_count, 1)

    @allure.title("Расчет процента видимых звезд")
    def test_visible_stars_percentage(self):
        Star.objects.create(
            name="Звезда 1", constellation=self.constellation,
            spectral_class="ВОТ", distance_light_years=548.0,
            is_visible_naked_eye=True
        )
        Star.objects.create(
            name="Звезда 3", constellation=self.constellation,
            spectral_class="ОХ", distance_light_years=860.0,
            is_visible_naked_eye=True
        )
        Star.objects.create(
            name="Невидимая звезда", constellation=self.constellation,
            spectral_class="Не видно", distance_light_years=10000.0,
            is_visible_naked_eye=False
        )

        self.assertEqual(self.constellation.visible_stars_percentage, 66.67)

    @allure.title("Расчет процента видимых звезд для пустого созвездия (0.0%)")
    def test_visible_stars_percentage_for_empty_constellation(self):
        self.assertEqual(self.constellation.visible_stars_percentage, 0.0)


@allure.epic("Django Unit-тесты")
@allure.feature("Бизнес-логика: Звезды и Планеты")
class StarTests(TestCase):
    def setUp(self):
        self.constellation = Constellation.objects.create(name="Орион",latin_name="Orion")

        self.star = Star.objects.create(
            name="Звезда 1", constellation=self.constellation,
            spectral_class="ВОТ", distance_light_years=100.0
        )

    @allure.title("Конвертация расстояния в парсеки")
    def test_distance_parsecs(self):
        expected = round(100.0 / 3.26156, 4)
        self.assertEqual(self.star.distance_parsecs, expected)

    @allure.title("Время полета света (в годах)")
    def test_light_travel_time_years(self):
        self.assertEqual(self.star.light_travel_time_years, 100.0)

    @allure.title("Подсчет общего числа планет у звезды")
    def test_planets_count(self):
        Planet.objects.create(name="Планета 1", star=self.star, is_habitable=True)
        Planet.objects.create(name="Планета 2", star=self.star, is_habitable=False)
        self.assertEqual(self.star.planets_count, 2)

    @allure.title("Расчет процента обитаемых планет")
    def test_habitable_planets_percentage(self):
        Planet.objects.create(name="Планета 1", star=self.star, is_habitable=True)
        Planet.objects.create(name="Планета 2", star=self.star, is_habitable=True)
        Planet.objects.create(name="Планета 3", star=self.star, is_habitable=False)
        Planet.objects.create(name="Планета 4", star=self.star, is_habitable=False)
        self.assertEqual(self.star.habitable_planets_percentage, 100.0)


@allure.epic("Астрономический сервис")
@allure.parent_suite("Бэкенд тесты (Django REST API & Unit)")
@allure.suite("Модули бизнес-логики")
@allure.feature("Созвездия")
class ConstellationApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.constellation = Constellation.objects.create(name="Орион", latin_name="Orion")

    @allure.title("GET /api/constellations/ — Получение списка")
    def test_list_constellations(self):
        response = self.client.get(reverse("constellation-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    @allure.title("POST /api/constellations/ — Создание созвездия")
    def test_create_constellation(self):
        data = {"name": "ИВАШКО","latin_name": "IVASHKO"}
        response = self.client.post(reverse("constellation-list"),data,format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Constellation.objects.get(pk=response.data["id"]).name, "ИВАШКО")

    @allure.title("DELETE /api/constellations/{id}/ — Удаление созвездия")
    def test_delete_constellation(self):
        response = self.client.delete(
            reverse("constellation-detail", kwargs={"pk": self.constellation.pk})
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Constellation.objects.filter(pk=self.constellation.pk).exists())