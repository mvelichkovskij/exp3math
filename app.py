"""
Streamlit-интерфейс для генератора математических заданий.
Предоставляет удобный веб-интерфейс с настройками и экспортм в JSON.
"""

import streamlit as st
from datetime import datetime
import json
from generators import generate_tasks, export_to_json


def main():
    # Настройка страницы
    st.set_page_config(
        page_title="Генератор математических заданий",
        page_icon="🧮",
        layout="wide"
    )
    
    # Заголовок приложения
    st.title("🧮 Генератор математических заданий для 5-6 классов")
    st.markdown("Создавайте задания по устному счёту и площади прямоугольника с автоматической валидацией и экспортом в JSON.")
    
    # Инициализация состояния сессии
    if 'generated_tasks' not in st.session_state:
        st.session_state.generated_tasks = []
    
    # ════════════════════════════════════════════════════════════════════════════
    # БОКОВАЯ ПАНЕЛЬ С НАСТРОЙКАМИ
    # ════════════════════════════════════════════════════════════════════════════
    
    with st.sidebar:
        st.header("⚙️ Настройки генератора")
        st.markdown("---")
        
        # Словарь для хранения конфигурации
        theme_config = {}
        
        # ════════════════════════════════════════════════════════════════════════
        # ТЕМА 1: УСТНЫЙ СЧЁТ
        # ════════════════════════════════════════════════════════════════════════
        
        st.subheader("ТЕМА: Устный счёт")
        
        # Создаем чекбоксы и слайдеры для каждого типа
        arithmetic_types = {
            "1.1": "Сложение двузначных чисел",
            "1.2": "Вычитание двузначных чисел", 
            "1.3": "Умножение на однозначное",
            "1.4": "Деление нацело",
            "1.5": "Текстовая задача (деревья)",
            "1.6": "На сколько меньше?",
            "1.7": "Во сколько раз больше?",
            "1.8": "Число больше на X",
            "1.9": "Число меньше на X",
            "1.10": "Число больше в X раз",
            "1.11": "Число меньше в X раз",
            "1.12": "Перевод единиц измерения"
        }
        
        arithmetic_config = {}
        for key, description in arithmetic_types.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                enabled = st.checkbox(description, key=f"arith_{key}")
            with col2:
                if enabled:
                    count = st.slider("", 0, 15, 0, key=f"arith_slider_{key}")
                    arithmetic_config[key] = count
                else:
                    arithmetic_config[key] = 0
        
        if any(count > 0 for count in arithmetic_config.values()):
            theme_config["Устный счёт"] = arithmetic_config
        
        st.markdown("---")
        
        # ════════════════════════════════════════════════════════════════════════
        # ТЕМА 12: ПЛОЩАДЬ ПРЯМОУГОЛЬНИКА
        # ════════════════════════════════════════════════════════════════════════
        
        st.subheader("ТЕМА: Площадь прямоугольника")
        
        area_types = {
            "12.1": "Прямоугольник по двум сторонам",
            "12.2": "Квадрат по стороне",
            "12.3": "Сторона + разница",
            "1.4": "Сторона + кратность",
            "12.5": "Периметр + одна сторона",
            "12.6": "Периметр + кратность сторон",
            "12.7": "Квадрат по периметру",
            "12.8": "Периметр + кратность сторон (сложный)",
            "12.9": "Периметр + разница сторон",
            "12.10": "Перевод гектаров в ары",
            "12.11": "Перевод м² в ары",
            "12.12": "Перевод аров и гектаров в м²",
            "12.13": "Перевод дм² и м² в см²",
            "12.14": "Равные площади фигур"
        }
        
        # Исправляем опечатку в ключе 12.4
        area_types_corrected = {
            "12.1": "Прямоугольник по двум сторонам",
            "12.2": "Квадрат по стороне",
            "12.3": "Сторона + разница",
            "12.4": "Сторона + кратность",  # Исправлено с "1.4" на "12.4"
            "12.5": "Периметр + одна сторона",
            "12.6": "Периметр + кратность сторон",
            "12.7": "Квадрат по периметру",
            "12.8": "Периметр + кратность сторон (сложный)",
            "12.9": "Периметр + разница сторон",
            "12.10": "Перевод гектаров в ары",
            "12.11": "Перевод м² в ары",
            "12.12": "Перевод аров и гектаров в м²",
            "12.13": "Перевод дм² и м² в см²",
            "12.14": "Равные площади фигур"
        }
        
        area_config = {}
        for key, description in area_types_corrected.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                enabled = st.checkbox(description, key=f"area_{key}")
            with col2:
                if enabled:
                    count = st.slider("", 0, 15, 0, key=f"area_slider_{key}")
                    area_config[key] = count
                else:
                    area_config[key] = 0
        
        if any(count > 0 for count in area_config.values()):
            theme_config["Площадь прямоугольника"] = area_config
        
        # Подсчёт общего количества заданий
        total_tasks = 0
        if "Устный счёт" in theme_config:
            total_tasks += sum(theme_config["Устный счёт"].values())
        if "Площадь прямоугольника" in theme_config:
            total_tasks += sum(theme_config["Площадь прямоугольника"].values())
        
        st.markdown("---")
        st.subheader(f"Всего заданий: {total_tasks}")
        
        # Кнопка генерации
        st.markdown("---")
        generate_button = st.button("🚀 Сгенерировать задания", type="primary", use_container_width=True, disabled=(total_tasks == 0))
        
        # Информация о приложении
        st.markdown("---")
        st.caption("Версия: 1.0.0")
        st.caption("© 2026 Генератор математических заданий")
    
    # ════════════════════════════════════════════════════════════════════════════
    # ГЕНЕРАЦИЯ ЗАДАНИЙ ПО КЛИКУ КНОПКИ
    # ════════════════════════════════════════════════════════════════════════════
    
    if generate_button:
        if total_tasks == 0:
            st.warning("⚠️ Укажите количество заданий хотя бы для одного типа.")
        else:
            try:
                with st.spinner("Генерация заданий..."):
                    # Генерация заданий
                    tasks = generate_tasks(theme_config)
                    st.session_state.generated_tasks = tasks
                
                st.success(f"✅ Успешно сгенерировано {total_tasks} заданий!")
                
                # Автоматический переход на вкладку "Предпросмотр"
                st.session_state.active_tab = "preview"
                
            except Exception as e:
                st.error(f"❌ Ошибка при генерации заданий: {str(e)}")
    
    # ════════════════════════════════════════════════════════════════════════════
    # ОСНОВНАЯ ОБЛАСТЬ: ВКЛАДКИ
    # ════════════════════════════════════════════════════════════════════════════
    
    if not st.session_state.generated_tasks:
        st.info("ℹ️ Настройте параметры в боковой панели и нажмите «Сгенерировать задания».")
        return
    
    # Создание вкладок
    tab_preview, tab_export = st.tabs(["📋 Предпросмотр", "💾 Экспорт"])
    
    # ════════════════════════════════════════════════════════════════════════════
    # ВКЛАДКА 1: ПРЕДПРОСМОТР
    # ════════════════════════════════════════════════════════════════════════════
    
    with tab_preview:
        st.subheader("Сгенерированные задания")
        
        # Подготовка данных для таблицы
        table_data = []
        for task in st.session_state.generated_tasks:
            table_data.append({
                "ID": task["id"],
                "Тип": task["type"],
                "Условие": task["problem_latex"],
                "Ответ": task["answer_latex"]
            })
        
        # Отображение таблицы
        st.dataframe(
            table_data,
            use_container_width=True,
            height=400,
            column_config={
                "ID": st.column_config.TextColumn("ID", width="small"),
                "Тип": st.column_config.TextColumn("Тип задания", width="medium"),
                "Условие": st.column_config.TextColumn("Условие", width="large"),
                "Ответ": st.column_config.TextColumn("Ответ", width="small")
            }
        )
        
        # Статистика
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Всего заданий", len(st.session_state.generated_tasks))
        with col2:
            unique_types = len(set(t["type"] for t in st.session_state.generated_tasks))
            st.metric("Уникальных типов", unique_types)
        with col3:
            st.metric("Дата генерации", datetime.now().strftime("%d.%m.%Y %H:%M"))
    
    # ════════════════════════════════════════════════════════════════════════════
    # ВКЛАДКА 2: ЭКСПОРТ
    # ════════════════════════════════════════════════════════════════════════════
    
    with tab_export:
        st.subheader("Экспорт в JSON")
        
        # Генерация JSON
        json_str = export_to_json(st.session_state.generated_tasks)
        
        # Превью JSON (первые 500 символов)
        preview_length = 500
        json_preview = json_str[:preview_length] + "..." if len(json_str) > preview_length else json_str
        
        st.text_area(
            "Превью JSON-файла",
            value=json_preview,
            height=300,
            disabled=True
        )
        
        # Кнопка скачивания
        st.markdown("---")
        timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
        filename = f"math_tasks_{timestamp}.json"
        
        st.download_button(
            label="📥 Скачать JSON-файл",
            data=json_str,
            file_name=filename,
            mime="application/json",
            type="primary",
            use_container_width=True
        )
        
        # Инструкция
        st.markdown("### ℹ️ Инструкция по использованию")
        st.markdown("""
        1. Скачайте JSON-файл с помощью кнопки выше
        2. Файл содержит:
           - Метаданные (дата генерации, общее количество заданий, темы)
           - Все задания со структурированными полями
        3. Формат совместим с системами импорта образовательных платформ
        4. Кодировка: UTF-8 (полная поддержка кириллицы)
        5. Имя файла включает дату и время генерации для удобства организации
        """)


if __name__ == "__main__":
    main()