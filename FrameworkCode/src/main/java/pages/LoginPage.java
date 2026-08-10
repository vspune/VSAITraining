package pages;

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;
import util.WaitUtils;

public class LoginPage {

    private final WebDriver driver;

    @FindBy(xpath = "//input[@id='username']")
    private WebElement username;

    @FindBy(xpath = "//input[@id='password']")
    private WebElement password;

    @FindBy(xpath = "//input[@id='Login']")
    private WebElement loginButton;

    @FindBy(xpath = "//input[@id='rememberUn']")
    private WebElement rememberMe;

    @FindBy(xpath = "//div[contains(@class,'loginError') or @id='error']")
    private WebElement errorMessage;

    public LoginPage(WebDriver driver) {
        this.driver = driver;
        PageFactory.initElements(driver, this);
    }

    public void open() {
        driver.get("https://login.salesforce.com/?locale=in");
    }

    public void enterUsername(String user) {
        username.clear();
        username.sendKeys(user);
    }

    public void enterPassword(String pass) {
        password.clear();
        password.sendKeys(pass);
    }

    public void toggleRememberMe() {
        try {
            if (!rememberMe.isSelected()) {
                rememberMe.click();
            }
        } catch (Exception ignored) {
        }
    }

    public void clickLogin() {
        loginButton.click();
    }

    public String getErrorText() {
        try {
            return WaitUtils.waitForVisibility(driver, "//div[contains(@class,'loginError') or @id='error']", 5).getText();
        } catch (Exception e) {
            return "";
        }
    }

    public boolean isUserLoggedIn() {
        try {
            WaitUtils.waitForUrlContains(driver, "lightning", 15);
            return driver.getCurrentUrl().contains("lightning");
        } catch (Exception e) {
            return false;
        }
    }
}
