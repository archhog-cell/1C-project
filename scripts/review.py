import os
import sys
import requests
import json

# === НАСТРОЙКИ YANDEXGPT ===
YANDEX_API_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

def get_catalog_id():
    """Получает ID каталога из переменной окружения"""
    return os.getenv("YANDEX_CATALOG_ID", "")

def read_diff():
    """Читает файл diff.txt"""
    try:
        with open("diff.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(" Файл diff.txt не найден")
        return ""

def ask_llm(diff_text):
    """Отправляет diff в YandexGPT и получает ответ"""
    print("Отправляем код на ревью в YandexGPT...")
    
    api_key = os.getenv("YANDEX_API_KEY")
    catalog_id = get_catalog_id()
    
    if not api_key:
        return "Ошибка: YANDEX_API_KEY не установлен в GitHub Secrets"
    
    if not catalog_id:
        return "Ошибка: YANDEX_CATALOG_ID не установлен в GitHub Secrets"
    
    # Формируем URI модели
    model_uri = f"gpt://{catalog_id}/yandexgpt-lite/latest"
    
    # Системный промпт — эксперт по 1С
    system_prompt = """Ты — Senior-разработчик 1С:Предприятие и строгий код-ревьюер.
Твоя задача — проверить предоставленный фрагмент кода на языке 1С (русский синтаксис).

Правила проверки:
1. Ищи запросы к базе данных (Запрос, ВЫБРАТЬ) внутри циклов (Для Каждого, Для, Пока) — это критическая ошибка производительности.
2. Проверяй наличие проверок на пустоту (НЕ ЗначениеЗаполнено, ПустаяСтрока) перед обращением к реквизитам объектов.
3. Ищи использование глобальных переменных — это нарушение стандартов 1С.
4. Проверяй соблюдение стандартов БСП (Библиотеки стандартных подсистем).
5. Обращай внимание на обработку исключений (Попытка/Исключение) — должны быть корректными.
6. Проверяй имена переменных и процедур на соответствие стандартам 1С ( CamelCase для процедур, camelCase для переменных).

Отвечай строго в формате Markdown на русском языке.
Структура ответа:
##  Результат код-ревью

###  Что сделано хорошо:
- ...

###  Замечания:
- **[КРИТИЧНО]** ... (если есть критические ошибки)
- **[ВАЖНО]** ... (если есть важные замечания)  
- **[СОВЕТ]** ... (если есть рекомендации)

###  Итог:
Краткое резюме (1-2 предложения).

Если ошибок не найдено, напиши: "Код соответствует стандартам 1С. Замечаний нет."
"""

    # Формируем запрос к YandexGPT API
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Api-Key {api_key}"
    }
    
    payload = {
        "modelUri": model_uri,
        "completionOptions": {
            "stream": False,
            "temperature": 0.3,  # Низкая температура для точности
            "maxTokens": "1500"
        },
        "messages": [
            {
                "role": "system",
                "text": system_prompt
            },
            {
                "role": "user",
                "text": f"Проверь следующие изменения в коде 1С:\n\n```diff\n{diff_text[:6000]}\n```"
            }
        ]
    }
    
    try:
        print(f"Отправляем запрос к YandexGPT (модель: yandexgpt-lite)...")
        print(f"Размер diff: {len(diff_text)} символов")
        
        response = requests.post(YANDEX_API_URL, json=payload, headers=headers, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            # Извлекаем текст ответа
            alternatives = result.get("result", {}).get("alternatives", [])
            if alternatives:
                review_text = alternatives[0].get("message", {}).get("text", "")
                print("Ответ получен от YandexGPT")
                return review_text
            else:
                return "YandexGPT не вернул альтернативы ответа"
        else:
            print(f"Ошибка API: {response.status_code}")
            print(f"Ответ: {response.text}")
            return f"Ошибка обращения к YandexGPT (код {response.status_code}). Проверьте API-ключ и ID каталога."
            
    except requests.exceptions.Timeout:
        return "Превышено время ожидания ответа от YandexGPT"
    except Exception as e:
        return f"Исключение при обращении к YandexGPT: {str(e)}"

def post_github_comment(comment_text):
    """Публикует комментарий в Pull Request"""
    pr_number = os.getenv("PR_NUMBER")
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPOSITORY")
    
    print(f"   Переменные окружения:")
    print(f"   PR_NUMBER: {pr_number}")
    print(f"   GITHUB_TOKEN: {'найден' if token else 'НЕ НАЙДЕН'}")
    print(f"   GITHUB_REPOSITORY: {repo}")
    
    if not all([pr_number, token, repo]):
        print("Не все переменные окружения установлены")
        return False
    
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    data = {"body": comment_text}
    
    print(f"Публикуем комментарий в PR #{pr_number}...")
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 201:
            print("Комментарий успешно опубликован!")
            return True
        else:
            print(f"Ошибка публикации: {response.status_code}")
            print(f"Ответ: {response.text}")
            return False
    except Exception as e:
        print(f"Исключение: {str(e)}")
        return False

if __name__ == "__main__":
    print("Запуск 1C Code Review с YandexGPT...")
    
    diff = read_diff()
    if not diff:
        print("Нет изменений для анализа")
        sys.exit(0)
    
    review_result = ask_llm(diff)
    
    print("\n--- РЕЗУЛЬТАТ РЕВЬЮ ---")
    print(review_result)
    print("----------------------\n")
    
    success = post_github_comment(review_result)
    
    if success:
        print("Ревью завершено успешно!")
        sys.exit(0)
    else:
        print("Ревью завершено, но комментарий не опубликован")
        sys.exit(0)