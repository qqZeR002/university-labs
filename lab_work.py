"""
Лабораторная работа для MacBook
Анализ данных о странах и спортивных результатах
"""

# ========== ИМПОРТ БИБЛИОТЕК ==========
import requests
import json
import os
import csv
import time
from typing import List, Dict, Any
from bs4 import BeautifulSoup

# ========== ЧАСТЬ 1: СТРАНЫ ЕВРОПЫ ==========

def get_european_countries():
    """Получает данные о европейских странах"""
    print("🌍 Запрос данных о европейских странах...")
    
    # URL для получения всех европейских стран
    url = "https://restcountries.com/v3.1/region/europe"
    
    try:
        # Делаем запрос к API
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Проверяем на ошибки
        
        # Преобразуем JSON ответ
        countries = response.json()
        print(f"✅ Получено {len(countries)} стран")
        
        return countries
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка при запросе: {e}")
        return []

def filter_countries(countries):
    """Фильтрует страны по условиям"""
    filtered = []
    
    for country in countries:
        # Проверяем площадь (больше 150000 км²)
        area = country.get('area', 0)
        if area <= 150000:
            continue
            
        # Проверяем валюту (не евро)
        currencies = country.get('currencies', {})
        uses_euro = 'EUR' in currencies
        
        if uses_euro:
            continue
            
        # Получаем название валюты
        currency_name = "Не указана"
        if currencies:
            first_currency = list(currencies.values())[0]
            currency_name = first_currency.get('name', 'Неизвестно')
        
        # Собираем данные
        country_data = {
            'name': country['name']['common'],
            'capital': country.get('capital', ['Не указана'])[0],
            'area': area,
            'population': country.get('population', 0),
            'currency': currency_name,
            'flag_png': country['flags']['png']
        }
        
        # Вычисляем плотность населения
        if area > 0:
            country_data['density'] = round(country_data['population'] / area, 2)
        else:
            country_data['density'] = 0
            
        filtered.append(country_data)
    
    print(f"✅ После фильтрации осталось {len(filtered)} стран")
    return filtered

def save_countries_to_json(countries):
    """Сохраняет данные в JSON файл"""
    with open('results.json', 'w', encoding='utf-8') as f:
        json.dump(countries, f, ensure_ascii=False, indent=2)
    print("📁 Данные сохранены в results.json")

def download_flag(url, country_name):
    """Скачивает флаг страны"""
    try:
        if not url:
            return
            
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Создаем имя файла
        filename = f"{country_name.lower().replace(' ', '_')}.png"
        
        with open(filename, 'wb') as f:
            f.write(response.content)
            
        print(f"   ✅ Флаг сохранен как {filename}")
        
    except Exception as e:
        print(f"   ❌ Ошибка при скачивании флага: {e}")

def part1_execute():
    """Выполняет первую часть задания"""
    print("\n" + "="*50)
    print("ЧАСТЬ 1: АНАЛИЗ ЕВРОПЕЙСКИХ СТРАН")
    print("="*50)
    
    # 1. Получаем данные
    all_countries = get_european_countries()
    if not all_countries:
        return
    
    # 2. Фильтруем
    filtered_countries = filter_countries(all_countries)
    if not filtered_countries:
        print("❌ Нет стран, соответствующих критериям")
        return
    
    # 3. Сохраняем в JSON
    save_countries_to_json(filtered_countries)
    
    # 4. Сортируем по плотности
    sorted_countries = sorted(filtered_countries, 
                             key=lambda x: x['density'], 
                             reverse=True)
    
    # 5. Выводим топ-3
    print("\n🏆 ТОП-3 СТРАНЫ ПО ПЛОТНОСТИ НАСЕЛЕНИЯ:")
    print("-"*40)
    
    for i, country in enumerate(sorted_countries[:3], 1):
        print(f"\n{i}. {country['name']}:")
        print(f"   📍 Столица: {country['capital']}")
        print(f"   📏 Площадь: {country['area']:,} км²")
        print(f"   👥 Население: {country['population']:,}")
        print(f"   📊 Плотность: {country['density']} чел/км²")
        print(f"   💰 Валюта: {country['currency']}")
        
        # Скачиваем флаг
        download_flag(country['flag_png'], country['name'])
    
    print("\n✅ Часть 1 завершена!")

# ========== ЧАСТЬ 2: СПОРТИВНЫЕ РЕЗУЛЬТАТЫ ==========

def analyze_url_structure():
    """Анализирует структуру URL сайта World Athletics"""
    print("\n🔍 Анализ структуры URL World Athletics...")
    
    # Основные параметры
    base_url = "https://www.worldathletics.org"
    disciplines = {
        'shot-put': 'Толкание ядра',
        'discus-throw': 'Метание диска',
        'javelin-throw': 'Метание копья',
        'hammer-throw': 'Метание молота'
    }
    
    print("\n📋 Шаблон URL:")
    print("   /records/toplists/{дисциплина}/outdoor/{пол}/senior/{год}")
    
    print("\n🏃 Дисциплины:")
    for eng, rus in disciplines.items():
        print(f"   • {eng} - {rus}")
    
    return base_url, disciplines

def scrape_discipline_results(base_url, discipline_eng, discipline_rus, gender, years):
    """Собирает результаты для одной дисциплины"""
    results = []
    
    print(f"\n🎯 Сбор данных: {discipline_rus} ({gender})")
    print(f"   Годы: {years[0]}-{years[-1]}")
    
    for year in years:
        try:
            # Формируем URL
            url = f"{base_url}/records/toplists/{discipline_eng}/outdoor/{gender}/senior/{year}"
            
            # Заголовки для имитации браузера
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            # Делаем запрос
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code != 200:
                print(f"   {year}: ❌ Ошибка {response.status_code}")
                continue
            
            # Парсим HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Ищем таблицу с результатами
            # Попробуем разные возможные селекторы
            table = None
            for selector in ['.records-table', 'table.table', 'table']:
                table = soup.select_one(selector)
                if table:
                    break
            
            if table:
                # Ищем строки таблицы
                rows = table.find_all('tr')[1:2]  # Берем только первую строку (топ-1)
                
                for row in rows:
                    cells = row.find_all('td')
                    
                    if len(cells) >= 6:
                        result_data = {
                            'year': year,
                            'discipline': discipline_rus,
                            'gender': 'Мужчины' if gender == 'men' else 'Женщины',
                            'rank': cells[0].text.strip(),
                            'result': cells[1].text.strip(),
                            'athlete': cells[2].text.strip(),
                            'country': cells[3].text.strip(),
                            'date': cells[4].text.strip() if len(cells) > 4 else '',
                            'url': url
                        }
                        results.append(result_data)
                        print(f"   {year}: ✅ Найден результат")
            
            # Пауза между запросами
            time.sleep(0.5)
            
        except Exception as e:
            print(f"   {year}: ❌ Ошибка - {str(e)[:50]}...")
            continue
    
    return results

def save_results_to_csv(results):
    """Сохраняет результаты в CSV файл"""
    if not results:
        print("❌ Нет данных для сохранения")
        return
    
    with open('top_results.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['year', 'discipline', 'gender', 'rank', 'result', 
                     'athlete', 'country', 'date', 'url']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    
    print(f"\n📁 Данные сохранены в top_results.csv")
    print(f"📊 Всего записей: {len(results)}")

def part2_execute():
    """Выполняет вторую часть задания"""
    print("\n" + "="*50)
    print("ЧАСТЬ 2: СБОР СПОРТИВНЫХ РЕЗУЛЬТАТОВ")
    print("="*50)
    
    # 1. Анализируем структуру
    base_url, disciplines = analyze_url_structure()
    
    # 2. Параметры сбора
    years = list(range(2001, 2025))  # 2001-2024
    genders = ['men', 'women']
    
    all_results = []
    
    # 3. Собираем данные для каждой дисциплины
    for discipline_eng, discipline_rus in disciplines.items():
        for gender in genders:
            results = scrape_discipline_results(
                base_url, 
                discipline_eng, 
                discipline_rus, 
                gender, 
                years[:3]  # Для теста берем только 3 года
                # Замените на years для сбора всех лет
            )
            all_results.extend(results)
    
    # 4. Сохраняем результаты
    save_results_to_csv(all_results)
    
    # 5. Выводим сводку
    if all_results:
        print("\n📈 СВОДКА ПОЛУЧЕННЫХ ДАННЫХ:")
        print("-"*40)
        
        # Группируем по дисциплинам
        for discipline in set(r['discipline'] for r in all_results):
            for gender in ['Мужчины', 'Женщины']:
                discipline_results = [
                    r for r in all_results 
                    if r['discipline'] == discipline and r['gender'] == gender
                ]
                
                if discipline_results:
                    latest = max(discipline_results, key=lambda x: x['year'])
                    print(f"\n{discipline} ({gender}):")
                    print(f"   🥇 Лучший результат: {latest['result']}")
                    print(f"   🏃 Спортсмен: {latest['athlete']}")
                    print(f"   🇺🇳 Страна: {latest['country']}")
                    print(f"   📅 Год: {latest['year']}")
    
    print("\n✅ Часть 2 завершена!")

# ========== ОСНОВНАЯ ПРОГРАММА ==========

def main():
    """Главная функция программы"""
    print("""
    🎓 ЛАБОРАТОРНАЯ РАБОТА
    Анализ данных о странах и спортивных результатах
    Для MacBook
    """)
    
    # Выполняем часть 1
    part1_execute()
    
    # Выполняем часть 2
    part2_execute()
    
    print("\n" + "="*50)
    print("🎉 ЛАБОРАТОРНАЯ РАБОТА ВЫПОЛНЕНА!")
    print("="*50)
    
    # Показываем созданные файлы
    print("\n📂 СОЗДАННЫЕ ФАЙЛЫ:")
    files = os.listdir('.')
    for file in files:
        if file.endswith(('.json', '.csv', '.png')):
            size = os.path.getsize(file)
            print(f"   • {file} ({size:,} bytes)")

# Запуск программы
if __name__ == "__main__":
    main()