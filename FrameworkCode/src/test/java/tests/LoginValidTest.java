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

public class LoginValidTest extends BaseTest {

    private LoginPage loginPage;

    @BeforeMethod(alwaysRun = true)
    public void prepare() {
        loginPage = new LoginPage(getDriver());
        loginPage.open();
    }

    @Epic("Authentication")
    @Feature("Login")
    @Story("Valid credentials")
    @Description("Verify that a user can login with valid credentials and reach the Lightning home")
    @Test(description = "Valid login should succeed")
    public void validLoginTest() {
        try {
            loginPage.enterUsername("valid_user@example.com");
            loginPage.enterPassword("ValidPassword123!");
            loginPage.clickLogin();
            Assert.assertTrue(loginPage.isUserLoggedIn(), "User should be logged in and land on Lightning") ;
        } catch (Exception e) {
            Assert.fail(e.getMessage());
        }
    }
}
