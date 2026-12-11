import os
import sys
import requests

# === НАСТРОЙКИ ===
LLM_API_URL = "http://localhost:11434/api/generate"  # Для Ollama (локально)
MODEL_NAME = "qwen2.5-coder:7b"

def read_diff():
    """Читает файл diff.txt и возвращает его содержимое"""
    try:
        with open("diff.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print("Файл diff.txt не найден")
        return ""

def ask_llm(diff_text):
    """Отправляет diff в LLM и получает ответ"""
    print("Отправляем код на ревью в LLM...")
    
    system_prompt = """Ты — Senior-разработчик 1С:Предприятие. 
Твоя задача — проверить изменения в коде (git diff) на языке 1С (русский синтаксис).
Ищи:
1. Запросы к базе данных внутри циклов (критично!).
2. Отсутствие проверок на пустоту перед обращением к реквизитам.
3. Нарушения стандартов 1С (БСП).
4. Глобальные переменные или плохие практики.

Отвечай кратко, по делу, на русском языке. Используй Markdown.
Если ошибок нет, так и напиши: "✅ Изменения выглядят отлично, нарушений не найдено"."""

    # === ЗАГЛУШКА ДЛЯ ТЕСТА ===
    result = """Автоматическое код-ревью"""
    
    return result

def post_github_comment(comment_text):
    """Публикует комментарий в Pull Request через GitHub API"""
    pr_number = os.getenv("PR_NUMBER")
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPOSITORY")  # Формат: "owner/repo"
    
    if not pr_number or not token:
        print("Переменные окружения PR_NUMBER или GITHUB_TOKEN не найдены")
        print("Комментарий не будет опубликован")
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
            print(response.text)
            return False
    except Exception as e:
        print(f"Исключение при публикации: {str(e)}")
        return False

if __name__ == "__main__":
    print("Запуск 1C Code Review...")
    
    # Читаем diff
    diff = read_diff()
    if not diff:
        print("Нет изменений для анализа")
        sys.exit(0)
    
    print(f"Размер diff: {len(diff)} символов")
    
    # Получаем ответ от LLM
    review_result = ask_llm(diff)
    
    print("\n--- РЕЗУЛЬТАТ РЕВЬЮ ---")
    print(review_result)
    print("----------------------\n")
    
    # Публикуем комментарий в PR
    success = post_github_comment(review_result)
    
    if success:
        print("Ревью завершено успешно!")
        sys.exit(0)
    else:
        print("Ревью завершено, но комментарий не опубликован")
        sys.exit(0)