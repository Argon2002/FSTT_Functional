package com.example;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.fail;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;

public class TestEditOwnerWithNotNumericTelephone extends BaseTest {


    @Test
    public void TestEditOwnerWithNotNumericTelephoneM() {

        String telephone = "abcdef";
        String lastName = "Black";

        driver.findElement(By.cssSelector("[title='find owners']")).click();

        driver.findElement(By.id("lastName")).sendKeys(lastName);

        driver.findElement(By.cssSelector("[type='submit']")).click();

        driver.findElement(By.linkText("Edit Owner")).click();

        driver.findElement(By.id("telephone")).clear();
        driver.findElement(By.id("telephone")).sendKeys(telephone);

        driver.findElement(By.cssSelector("[type='submit']")).click();

        try {

            assertEquals("Telephone must be a 10-digit number",
                    driver.findElement(By.className("help-inline")).getText());

        } catch (Exception e) {

            fail("Telephone control does not work !: " + e.getMessage());
        }
    }

}
