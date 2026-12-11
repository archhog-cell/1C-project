import os
import sys
import subprocess

# === НАСТРОЙКИ (измените под себя) ===
# Путь к папке вашей базы 1С (как в списке баз 1С:Предприятие)
IB_PATH = r"C:\Users\georg\Documents\ванси\Обучение\2_8\db"

# Путь к исполняемому файлу 1С
DESIGNER_PATH = r"C:\Program Files (x86)\1cv8t\8.3.27.1606\bin\1cv8t.exe"

# Папка для выгрузки (относительно корня репозитория)
DUMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")

def main():
    print("Запуск выгрузки конфигурации 1С...")
    
    # Создаем папку src, если её нет
    os.makedirs(DUMP_DIR, exist_ok=True)
    
    # Формируем команду для 1С
    # DESIGNER /F <путь_к_базе> /DumpConfigToFiles <путь_к_папке> /Out log.txt
    command = [
        DESIGNER_PATH,
        "DESIGNER",
        "/F", IB_PATH,
        "/DumpConfigToFiles", DUMP_DIR,
        "/UpdateConfigOnServerChanged",
        "/Out", "dump_log.txt"
    ]
    
    try:
        # Запускаем 1С в фоновом режиме
        print(f" Выполняется: {' '.join(command)}")
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        
        if result.returncode == 0:
            print("Конфигурация успешно выгружена в папку src/")
        else:
            print(f"Ошибка выгрузки. Код: {result.returncode}")
            print(result.stderr)
            sys.exit(1)
    except FileNotFoundError:
        print(f"Не найден файл 1С по пути: {DESIGNER_PATH}")
        print("Проверьте версию платформы")
        sys.exit(1)

if __name__ == "__main__":
    main()