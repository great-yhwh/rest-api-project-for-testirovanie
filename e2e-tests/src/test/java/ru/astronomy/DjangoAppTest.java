package ru.astronomy;

import io.qameta.allure.*;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static com.codeborne.selenide.Condition.*;
import static com.codeborne.selenide.Selenide.*;

@Epic("Астрономический сервис")
@Feature("Фронтенд и E2E тесты (Java Selenide)")
@Story("Панель управления Django")
@DisplayName("E2E: Проверка UI интерфейса")
public class DjangoAppTest extends BaseTest {

    @Test
    @DisplayName("Проверка страницы входа в Django Admin")
    @Description("Тест проверяет доступность панели администрирования Django и наличие полей логина")
    @Severity(SeverityLevel.BLOCKER)
    @Owner("QA Automation")
    void testDjangoAdminLoginPage() {
        openAdminPage();
        verifyAdminElements();
    }

    @Test
    @DisplayName("Проверка валидации: ошибка при неверном пароле в Admin")
    @Severity(SeverityLevel.CRITICAL)
    @Owner("QA Automation")
    void testAdminNegativeLogin() {
        openAdminPage();
        performLogin("wrong_astronomer", "wrong_password");
        verifyLoginErrorMessage();
    }

    @Test
    @DisplayName("Проверка падения теста (для проверки генерации скриншота в Allure)")
    @Severity(SeverityLevel.MINOR)
    @Owner("QA Automation")
    void testIntentionalFailureForScreenshot() {
        openAdminPage();
        checkNonExistentElement(); // шаг специально упадет, чтобы Allure сделал скриншот
    }

    @Step("Открываем страницу Django Admin")
    void openAdminPage() {
        open("/admin/login/");
    }

    @Step("Проверяем наличие формы входа Django")
    void verifyAdminElements() {
        $("#id_username").shouldBe(visible);
        $("#id_password").shouldBe(visible);
        $("input[type='submit']").shouldBe(visible);
    }

    @Step("Вводим логин '{username}' и пароль")
    void performLogin(String username, String password) {
        $("#id_username").setValue(username);
        $("#id_password").setValue(password);
        $("input[type='submit']").click();
    }

    @Step("Проверяем сообщение об ошибке")
    void verifyLoginErrorMessage() {
        $(".errornote").shouldBe(visible);
    }

    @Step("Ищем несуществующий элемент (тест должен упасть со скриншотом)")
    void checkNonExistentElement() {
        $("#non-existent-telescope-button").shouldBe(visible);
    }
}