AgroVista. Проект XeLaTeX
Для курсовой выберите main.tex. В преамбуле замените аргумент команды \cwgroup, например \cwgroup{НОМЕР ГРУППЫ}. Сохраните внешние фигурные скобки. Номер группы неизвестен.
Для презентации выберите Defense.tex. Для речи и вопросов комиссии выберите Speech.tex.
Сборка локально из корня распакованного архива
xelatex main.tex
xelatex main.tex
xelatex main.tex
xelatex Defense.tex
xelatex Speech.tex

В Overleaf загрузите ZIP как проект и выберите компилятор XeLaTeX. Шрифты, графики и класс оформления входят в архив.
Электронное поле для ввода группы добавлено только в готовом PDF курсовой. В LaTeX номер указывают в main.tex.

Шаблон https://github.com/kalitvin/tim_coursework_template/tree/main/XeLaTeX
Сохранены поля, шрифты, оформление разделов и структура шаблона. В timcw.cls адаптирован титул под данные студентки и руководителя. Пакет misccorr подключается при наличии. Оформление таблиц задано в main.tex и Defense.tex.
