package tests;

import base.BaseTest;
import io.qameta.allure.Description;
import io.qameta.allure.Epic;
import io.qameta.allure.Feature;
import io.qameta.allure.Story;
import org.testng.Assert;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;
import pages.LoginPage;

public class LoginInvalidTest extends BaseTest {

    private LoginPage loginPage;

    @BeforeMethod(alwaysRun = true)
    public void prepare() {
        loginPage = new LoginPage(getDriver());
        loginPage.open();
    }

    @Epic("Authentication")
    @Feature("Login")
    @Story("Invalid credentials")
    @Description("Verify that login with invalid credentials shows an error message")
    @Test(description = "Invalid login should show error")
    public void invalidLoginTest() {
        try {
            loginPage.enterUsername("invalid_user@example.com");
            loginPage.enterPassword("WrongPassword");
            loginPage.clickLogin();
            String err = loginPage.getErrorText();
            Assert.assertTrue(err != null && !err.isEmpty(), "Error message should be displayed for invalid login");
        } catch (Exception e) {
            Assert.fail(e.getMessage());
        }
    }
}
