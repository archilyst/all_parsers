from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
from datetime import datetime
import os


def save_to_json(data, filename=None):
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"sports_data_{timestamp}.json"

    if not os.path.exists('data'):
        os.makedirs('data')

    filepath = os.path.join('data', filename)

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Данные успешно сохранены в {filepath}")
        return filepath
    except Exception as e:
        print(f"Ошибка при сохранении файла: {e}")
        return None

def parse_sports_ru_basketball():
    url = "https://m.sports.ru/basketball/club/"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            table = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "ratings-table"))
            )
        except:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        table = driver.find_element(By.CSS_SELECTOR, "table.ratings-table.tags-rating.js-active")

        if table:
            rows = table.find_elements(By.TAG_NAME, "tr")[1:11]

            for i, row in enumerate(rows, 1):
                try:
                    name_element = row.find_element(By.CLASS_NAME, "name")
                    name = name_element.text.strip()

                    count_element = row.find_element(By.CLASS_NAME, "count")
                    count = count_element.text.strip()

                    club_data = {
                        'name': name,
                        'count': count
                    }

                    results.append(club_data)

                except Exception as e:
                    results.append({
                        'name': f"Ошибка: {e}",
                        'count': 'N/A'
                    })

        driver.quit()
        return results

    except Exception as e:

        return []


if __name__ == "__main__":
    results = parse_sports_ru_basketball()
    print(results)
    save_to_json(results, "basketball_ratings.json")


def parse_teams_selenium(url, game_name):
    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            team_table = wait.until(
                EC.presence_of_element_located((By.ID, "team_list"))
            )
        except:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        tbody = driver.find_element(By.ID, "team_list")

        if tbody:
            rows = tbody.find_elements(By.TAG_NAME, "tr")[:10]

            for i, row in enumerate(rows, 1):
                try:
                    team_name_element = row.find_element(By.CLASS_NAME, "teamname2")
                    team_name = team_name_element.text.strip()

                    rating_element = row.find_element(By.CLASS_NAME, "text-right.teamraiting")
                    rating = rating_element.text.strip()

                    team_data = {
                        'name': team_name,
                        'rating': rating
                    }

                    results.append(team_data)

                except Exception as e:
                    try:
                        cells = row.find_elements(By.TAG_NAME, "td")
                        if len(cells) >= 2:
                            team_name = cells[1].text.strip() if len(cells) > 1 else "Неизвестно"
                            rating = cells[-1].text.strip() if cells else "N/A"

                            team_data = {
                                'name': team_name,
                                'rating': rating
                            }
                            results.append(team_data)
                    except:
                        results.append({'name': f"Ошибка строки {i}", 'rating': 'N/A'})

        driver.quit()
        return results

    except Exception as e:
        return []


def parse_all_games():
    games = [
        {
            'url': 'https://game-tournaments.com/dota-2/team',
            'name': 'Dota 2',
            'parser': parse_teams_selenium
        },
        {
            'url': 'https://game-tournaments.com/csgo/team',
            'name': 'CS2',
            'parser': parse_teams_selenium
        },
        {
            'url': 'https://game-tournaments.com/valorant/team',
            'name': 'Valorant',
            'parser': parse_teams_selenium
        },
        {
            'url': 'https://game-tournaments.com/lol/team',
            'name': 'League of Legends',
            'parser': parse_teams_selenium
        }
    ]

    all_results = {}

    for game in games:
        results = game['parser'](game['url'], game['name'])
        all_results[game['name']] = results

        time.sleep(2)

    return all_results


if __name__ == "__main__":
    results = parse_all_games()
    print(results)
    save_to_json(results, "esports_ratings.json")


def parse_f1_news():
    url = "https://www.f1news.ru/Championship/2025/personpoints.shtml"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=ru-RU,ru;q=0.9,en;q=0.8")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            table_wrap = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "post-table__wrap"))
            )


        except Exception as e:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        table_wrap = driver.find_element(By.CLASS_NAME, "post-table__wrap")

        if table_wrap:
            table = table_wrap.find_element(By.TAG_NAME, "table")
            rows = table.find_elements(By.TAG_NAME, "tr")

            count = 0
            processed_rows = 0

            for i, row in enumerate(rows):
                if i == 0:
                    continue

                if count >= 10:
                    break

                try:
                    center_cells = row.find_elements(By.CSS_SELECTOR, '[align="center"]')

                    if len(center_cells) >= 2:
                        all_cells = row.find_elements(By.TAG_NAME, "td")
                        second_center_index = None

                        center_count = 0
                        for idx, cell in enumerate(all_cells):
                            if cell.get_attribute("align") == "center":
                                center_count += 1
                                if center_count == 2:
                                    second_center_index = idx
                                    break

                        if second_center_index is not None:
                            text_parts = []
                            for i in range(second_center_index + 1):
                                if i < len(all_cells):
                                    cell_text = all_cells[i].text.strip()
                                    if cell_text:
                                        text_parts.append(cell_text)

                            if text_parts:
                                row_data = {
                                    'name': text_parts[0][3:],
                                    'team': text_parts[1],
                                    'points': text_parts[2]
                                }

                                results.append(row_data)
                                count += 1

                    processed_rows += 1

                except Exception as e:
                    continue

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_f1_news()
    print(results)
    save_to_json(results, "f1_ratings.json")



def parse_espn_nhl_power_rankings():
    url = "https://www.espn.com/nhl/story/_/id/44140834/nhl-power-rankings-2024-2025-best-teams-standings-trends"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=en-US,en;q=0.9")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 25)

        try:
            article_body = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "article-body"))
            )
        except Exception as e:
            driver.quit()
            return []

        time.sleep(10)

        results = []

        h2_elements = article_body.find_elements(By.TAG_NAME, "h2")

        for i, h2 in enumerate(h2_elements[:10]):
            try:
                h2_text = h2.text.strip()
                if h2_text:
                    next_element = h2.find_element(By.XPATH, "./following-sibling::*[1]")
                    description = ""

                    current_element = next_element
                    while current_element and current_element.tag_name != "h2":
                        description += current_element.text.strip() + " "
                        current_element = current_element.find_element(By.XPATH, "./following-sibling::*[1]")

                    description = description.strip()

                    team_data = {
                        'team_name': h2_text[3:],
                    }

                    results.append(team_data)

            except Exception as e:
                continue

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_espn_nhl_power_rankings()
    print(results)
    save_to_json(results, "nhl_ratings.json")



def parse_ggscore_pubg():
    url = "https://ggscore.com/ru/pubg/team"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            table = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "mtable"))
            )
        except:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        table = driver.find_element(By.CLASS_NAME, "mtable")

        if table:
            t_items = table.find_elements(By.CLASS_NAME, "t-item")[:10]

            for i, item in enumerate(t_items, 1):
                try:
                    full_text = item.text.strip().split('\n')
                    names = full_text[1].split(' ')
                    data = full_text[2].split(' ')

                    item_data = {
                        'name': ' '.join(names[1:]),
                        'points': data[0]
                    }

                    results.append(item_data)

                except Exception as e:
                    results.append({
                        'full_text': f"Ошибка: {e}",
                    })

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_ggscore_pubg()
    print(results)
    save_to_json(results, "pubg_ratings.json")


def parse_sportbox_tennis_both_tables():
    url = "https://news.sportbox.ru/Vidy_sporta/Tennis/ATP/stats/reiting_1"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            tables = wait.until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "global-table"))
            )
        except:
            driver.quit()
            return []

        time.sleep(3)

        results = {
            'table_1': [],
            'table_2': []
        }

        tables = driver.find_elements(By.CLASS_NAME, "global-table")

        if len(tables) >= 2:
            table1 = tables[0]
            clickable_items_1 = table1.find_elements(By.CLASS_NAME, "clickable")[:10]

            for i, item in enumerate(clickable_items_1, 1):
                try:
                    full_text = item.text.strip().split('\n')

                    item_data = {
                        'name': full_text[1][1:],
                        'points': full_text[2]
                    }

                    results['table_1'].append(item_data)

                except Exception as e:
                    results['table_1'].append({
                        'full_text': f"Ошибка: {e}",
                    })

            table2 = tables[1]
            clickable_items_2 = table2.find_elements(By.CLASS_NAME, "clickable")[:10]

            for i, item in enumerate(clickable_items_2, 1):
                try:
                    full_text = item.text.strip().split('\n')

                    item_data = {
                        'name': full_text[1],
                        'points': full_text[2]
                    }

                    results['table_2'].append(item_data)

                except Exception as e:
                    results['table_2'].append({
                        'full_text': f"Ошибка: {e}",
                    })

        driver.quit()
        return results

    except Exception as e:
        return {'table_1': [], 'table_2': []}


if __name__ == "__main__":
    results = parse_sportbox_tennis_both_tables()
    print(results)
    save_to_json(results, "tennis_ratings.json")



def parse_wtt_rankings():
    url = "https://www.worldtabletennis.com/rankings"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=en-US,en;q=0.9")
        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)
        driver.get(url)

        wait = WebDriverWait(driver, 20)

        try:
            container = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".my-5.ng-star-inserted"))
            )
        except Exception as e:
            driver.quit()
            return []

        time.sleep(5)

        results = []

        try:
            table = container.find_element(By.CSS_SELECTOR, 'table[style*="width: 100%"]')

            rows = table.find_elements(By.CSS_SELECTOR, "tr")

            target_indices = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
            result_count = 0

            for idx in target_indices:
                if idx < len(rows):
                    try:
                        row = rows[idx]

                        name_element = row.find_element(By.CSS_SELECTOR, ".fw600.link_on_hover")
                        player_name = name_element.text.strip()

                        expand_element = row.find_element(By.CSS_SELECTOR, ".expand-icon-space")
                        rating_info = expand_element.text.strip()

                        player_data = {
                            'player_name': player_name,
                            'rating_info': rating_info
                        }

                        results.append(player_data)
                        result_count += 1

                    except Exception as e:
                        continue
        except Exception as e:
            return []

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_wtt_rankings()
    print(results)
    save_to_json(results, "table_tennis_ratings.json")



def parse_uefa_club_rankings():
    url = "https://ru.uefa.com/nationalassociations/uefarankings/club/?year=2026"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=ru-RU,ru;q=0.9,en;q=0.8")
        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 20)

        try:
            container = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "ag-center-cols-container"))
            )

        except Exception as e:
            driver.quit()
            return []

        time.sleep(5)

        results = []

        even_rows = container.find_elements(By.CSS_SELECTOR,
                                            ".ag-row-even.ag-row.ag-row-level-0.ag-row-position-absolute")

        for i, row in enumerate(even_rows[:10]):
            try:
                primary_slot = row.find_element(By.CSS_SELECTOR, '[slot="primary"]')
                club_name = primary_slot.text.strip()

                rating_cell = row.find_element(By.CSS_SELECTOR,
                                               '.ag-cell.ag-cell-not-inline-editing.ag-cell-auto-height.pk-font--base-bold .ag-cell-value')
                rating = rating_cell.text.strip()

                club_data = {
                    'position': i * 2 + 1,
                    'club_name': club_name,
                    'rating': rating,
                }

                results.append(club_data)

            except Exception as e:
                continue

        odd_rows = container.find_elements(By.CSS_SELECTOR,
                                           ".ag-row-odd.ag-row-no-focus.ag-row.ag-row-level-0.ag-row-position-absolute")

        for i, row in enumerate(odd_rows[:9]):
            try:
                primary_slot = row.find_element(By.CSS_SELECTOR, '[slot="primary"]')
                club_name = primary_slot.text.strip()

                rating_cell = row.find_element(By.CSS_SELECTOR,
                                               '.ag-cell.ag-cell-not-inline-editing.ag-cell-auto-height.pk-font--base-bold .ag-cell-value')
                rating = rating_cell.text.strip()

                club_data = {
                    'position': i * 2 + 2,
                    'club_name': club_name,
                    'rating': rating,
                }

                results.append(club_data)

            except Exception as e:
                continue

        results.sort(key=lambda x: x['position'])

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_uefa_club_rankings()
    print(results)
    save_to_json(results, "football_ratings.json")


def parse_ufc_rankings():
    url = "https://www.ufc.ru/rankings"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=ru-RU,ru;q=0.9,en;q=0.8")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            table = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "cols-0"))
            )
        except:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        tables = driver.find_elements(By.CLASS_NAME, "cols-0")

        if tables:
            first_table = tables[0]

            title_elements = first_table.find_elements(By.CLASS_NAME, "views-field-title")[:10]

            for i, element in enumerate(title_elements, 1):
                try:
                    full_text = element.text.strip()
                    try:
                        link_element = element.find_element(By.TAG_NAME, "a")
                        link = link_element.get_attribute("href")
                        link_text = link_element.text.strip()
                    except:
                        link = "Нет ссылки"
                        link_text = "Нет текста ссылки"

                    item_data = {
                        'full_text': full_text,
                    }

                    results.append(item_data)

                except Exception as e:
                    results.append({
                        'full_text': f"Ошибка: {e}",
                    })

        driver.quit()
        return results

    except Exception as e:

        return []


if __name__ == "__main__":
    results = parse_ufc_rankings()
    print(results)
    print(len(results))
    save_to_json(results, "ufc_ratings.json")


def parse_volleyball_world_rankings():
    url = "https://en.volleyballworld.com/volleyball/world-ranking/men"

    try:
        options = Options()
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--accept-language=en-US,en;q=0.9")

        service = Service("chromedriver.exe")
        driver = webdriver.Chrome(service=service, options=options)

        driver.get(url)

        wait = WebDriverWait(driver, 15)

        try:
            table = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "vbw-wr-table-volleyball"))
            )
        except Exception as e:
            driver.quit()
            return []

        time.sleep(3)

        results = []

        table = driver.find_element(By.CSS_SELECTOR, "table.vbw-o-table.vbw-wr-table.vbw-wr-table-volleyball")

        if table:
            rows = table.find_elements(By.TAG_NAME, "tr")

            data_rows = []
            for row in rows:
                try:
                    row.find_element(By.CLASS_NAME, "vbw-mu__team__name-fed")
                    data_rows.append(row)
                    if len(data_rows) >= 10:
                        break
                except:
                    continue

            for i, row in enumerate(data_rows, 1):
                try:
                    team_name_element = row.find_element(By.CLASS_NAME, "vbw-mu__team__name-fed")
                    team_name = team_name_element.text.strip()

                    points_element = row.find_element(By.CLASS_NAME, "vbw-o-table__cell.points")
                    points = points_element.text.strip()

                    try:
                        rank_element = row.find_element(By.CLASS_NAME, "vbw-o-table__cell.rank")
                        rank = rank_element.text.strip()
                    except:
                        rank = str(i)

                    team_data = {
                        'team_name': team_name,
                        'points': points
                    }

                    results.append(team_data)

                except Exception as e:
                    results.append({
                        'team_name': f"Ошибка: {e}",
                        'points': 'N/A'
                    })

        driver.quit()
        return results

    except Exception as e:
        return []


if __name__ == "__main__":
    results = parse_volleyball_world_rankings()
    print(results)
    save_to_json(results, "volleyball_ratings.json")