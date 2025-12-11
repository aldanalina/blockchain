import logging

logging.basicConfig(level=logging.INFO, filename="lab4.log",filemode="w")


def safe_addition(a, b):
    try:
        result = int(a) + int(b)
        print("Нәтиже:", result)
    except ValueError:
        logging.warning("Санды дұрыс енгіз!")
        result = 0
    return result

# Тест
safe_addition(10, 5)
safe_addition("abc", 5)
