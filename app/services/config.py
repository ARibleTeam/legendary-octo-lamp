import json
import os

class Config:
    """
    Класс, реализующий методы для работы с конфигурацией из переменных окружения.
    """

    _required_keys = ['GLPI_API_TOKEN', 'GLPI_USER_NAME', 'GLPI_BASE_URL', 'AI_API_TOKEN', 'FREQUENCY']

    def __init__(self):
        """
        Инициализация класса Config для работы с переменными окружения.
        """
        self._config = self.load_config()

    def _validate_required_keys(self, config: dict) -> None:
        """
        Проверяет наличие всех обязательных ключей в конфигурационном словаре.

        :param config: Словарь, содержащий конфигурационные данные
        :raises ValueError: если отсутствуют обязательные ключи
        """
        missing = [key for key in self._required_keys if not config.get(key)]
        if missing:
            raise ValueError(f"Отсутствуют обязательные ключи: {', '.join(missing)}")

    def load_config(self) -> dict:
        """
        Используется для получения данных из переменных окружения.
        Включает проверку наличия обязательных переменных.

        :return: Словарь с данными из переменных окружения
        """

        config = {key: os.getenv(key) for key in self._required_keys}
        
        self._validate_required_keys(config)
        
        return config

    async def save_config(self, config_dict: dict) -> None:
        """
        Обновляет конфигурационные данные объекта.
        
        :param new_config: Словарь с новыми значениями конфигурации
        :raises ValueError: если отсутствуют обязательные ключи
        """
        self._validate_required_keys(config_dict)
        self._config = config_dict

    async def get(self, key: str) -> str:
        """
        Возвращает значение из конфигурации по заданному ключу.

        :param key: Имя ключа конфигурации (например, 'GLPI_API_TOKEN')
        :return: Значение, связанное с ключом, или None, если ключ отсутствует
        """
        return self._config.get(key)

    async def get_all(self) -> dict:
        """
        Возвращает все значения конфигурации.

        :return: Ключи и значения конфигурации, или None, если конфигурация отсутствует
        """
        return self._config
    

config = Config()
