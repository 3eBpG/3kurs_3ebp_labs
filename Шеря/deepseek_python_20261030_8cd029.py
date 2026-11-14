import matplotlib.pyplot as plt
import numpy as np

def parse_input_data(input_string):
    """
    Преобразует строку с числами (табуляция или пробелы) в список float.
    """
    # Заменяем запятые на точки, если вдруг данные скопированы из русской локали
    clean_string = input_string.replace(',', '.')
    # Разбиваем по пробельным символам и преобразуем в числа
    return [float(x) for x in clean_string.split()]

def main():
    print("=== Построение графика U(I) ===")
    print("Пожалуйста, вставьте данные для ВЕРХНЕЙ строки таблицы (без фильтра).")
    print("Формат: U1 I1 U2 I2 U3 I3 ... (через пробел или табуляцию)")
    print("Пример: 11.67 5.836 3.587 5.978 ...")
    
    # Ввод данных для верхней строки
    row_top_input = input("Верхняя строка: ")
    
    print("\nТеперь вставьте данные для НИЖНЕЙ строки таблицы (с CLC-фильтром).")
    
    # Ввод данных для нижней строки
    row_bottom_input = input("Нижняя строка: ")

    # Парсинг данных
    try:
        data_top = parse_input_data(row_top_input)
        data_bottom = parse_input_data(row_bottom_input)
    except ValueError:
        print("Ошибка: Не удалось распознать числа. Убедитесь, что вы вставили только цифры.")
        return

    # Проверка, что данные парные (U и I)
    if len(data_top) % 2 != 0 or len(data_bottom) % 2 != 0:
        print("Ошибка: Количество чисел должно быть четным (пара U и I для каждой точки).")
        return

    # Разделение на U (напряжение) и I (ток)
    # U - это четные индексы (0, 2, 4...), I - нечетные (1, 3, 5...)
    U_top = data_top[0::2]
    I_top = data_top[1::2]
    
    U_bottom = data_bottom[0::2]
    I_bottom = data_bottom[1::2]

    # Создание графика
    plt.figure(figsize=(10, 6))

    # Построение верхней линии (например, синий цвет)
    plt.plot(I_top, U_top, marker='o', linestyle='-', color='blue', label='Без фильтра (верхняя строка)')

    # Построение нижней линии (например, красный цвет)
    plt.plot(I_bottom, U_bottom, marker='s', linestyle='--', color='red', label='С CLC-фильтром (нижняя строка)')

    # Настройка осей и заголовков
    plt.title('Вольт-амперная характеристика (ВАХ)')
    plt.xlabel('Ток I, мА')
    plt.ylabel('Напряжение U, В')
    plt.grid(True, which='both', linestyle='--', alpha=0.7)
    plt.legend() # Показать легенду (подписи линий)

    # Показать график
    plt.show()

if __name__ == "__main__":
    main()