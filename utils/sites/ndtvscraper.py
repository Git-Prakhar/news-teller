from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from utils.helpers.seleniumConfig import get_selenium

def getNDTV(genre, allLinks):
    if genre not in allLinks["ndtv"]:
        raise Exception("Invalid Genre")
    
    news = []
    url = allLinks["ndtv"][genre]
    driver = get_selenium()

    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_all_elements_located((By.CLASS_NAME, "NwsLstPg_txt-wrp")))
        articles = driver.find_elements(By.CLASS_NAME, "NwsLstPg_txt-wrp")
        print("Found Articles: ", len(articles))

        for i, article in enumerate(articles):
            try:
                headline_tag = article.find_element(By.CLASS_NAME, "NwsLstPg_ttl")
                link_tag = headline_tag.find_element(By.TAG_NAME, "a")

                headline = link_tag.text
                article_url = link_tag.get_attribute("href")

                subText = ""
                try:
                    subtext_tag = article.find_element(By.CLASS_NAME, "NwsLstPg_txt")
                    subText = subtext_tag.text
                except:
                    pass

                news.append({
                    "title": headline,
                    "link": article_url,
                    "summary": subText
                })
            except Exception as e:
                print(f"Error processing article {i}: {e}")
                continue

    except Exception as e:
        print("Error:", e)
    finally:
        driver.quit()

    return news