import requests


class GLPI:
    """
    Класс, реализующий методы для работы с GLPI системой
    """
    
    # Диапазон страниц возвращаемых устройств
    RANGE = "0-9999"

    def __init__(self, api_token, user_name, base_url):
        """
        Инициализация класса GLPI.

        :param api_token: Токен для работы с API GLPI.
        :param user_name: Ник пользователя, от имени которого будут происходить изменения.
        :param base_url: Базовый URL GLPI. По умолчанию берётся из переменной окружения GLPI_BASE_URL.
        """

        self._base_url = base_url
        self._glpi_url = f"{self._base_url}/{user_name}/apirest.php"
        self._api_token = api_token
        self._session_token = self.__get_session_token()

    def __get_session_token(self) -> str:
        """
        Метод для получения токена сессии. Используется для работы с API GLPI.

        :return: Строка, токен сессии
        """

        endpoint = self._glpi_url + '/initSession'
        headers = {
            "Authorization": f"user_token {self._api_token}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.get(endpoint, headers=headers)
            response_data = response.json()
            return response_data['session_token']
        except Exception as error:
            raise RuntimeError(f"Ошибка при получении токена сессии GLPI: {error}")

    async def get_monitor_model(self, monitor_id: int) -> str:
        """
        Возвращает название модели монитора.

        :param monitor_id: ID монитора из GLPI
        :return: Строка, название модели
        """

        endpoint = f"{self._glpi_url}/MonitorModel/{monitor_id}"
        headers = {
            "Session-Token": self._session_token,
            "Content-Type": "application/json"
        }
        params = {
            "range": GLPI.RANGE,
        }
        try:
            response = requests.get(endpoint, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                return data['name']
            else:
                print(f"Ошибка: {response.status_code}")
                print(response.text)

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ошибка при получении мониторов: {e}")

    async def update_item_data(self, device_type: str, item_id: int, new_data: dict) -> bool:
        """
        Обновляет данные устройства в системе GLPI.

        :param device_type: Тип устройства в системе GLPI
        :param item_id: ID устройства в системе GLPI
        :param new_data: Новые данные об устройстве
        :return: True, если запись прошла успешно, False в случае неудачи.
        """

        endpoint = f"{self._glpi_url}/{device_type}/{item_id}"

        headers = {
            "Session-Token": self._session_token,
            "Content-Type": "application/json"
        }
        try:
            response = requests.put(
                endpoint,
                headers=headers,
                json=new_data
            )
            return response.status_code == 200
        except Exception as e:
            raise RuntimeError(f"Ошибка при обновлении данных монитора: {e}")

    async def get_devices(self, device_type: str) -> list:
        """
        Возвращает список устройств по типу устройства.

        :param device_type: Тип устройства в системе GLPI
        :return: Список устройств на страницах [0 ; GLPI.RANGE]
        """

        url = f"{self._glpi_url}/{device_type}"
        headers = {
            "Session-Token": self._session_token,
            "Content-Type": "application/json"
        }
        params = {
            "range": GLPI.RANGE,
        }
        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                devices = response.json()
                return devices
            elif response.status_code == 206:
                print("Получена частичная информация (pagination limit)")
                devices = response.json()
                return devices
            else:
                raise RuntimeError(f"Ошибка получения списка устройств. Неверный код ответа: {response.status_code}")
        except requests.exceptions.RequestException as e:
            RuntimeError(f"Ошибка получения списка устройств: {e}")

    async def get_computers_info(self) -> list:
        """
        Возвращает список компьютеров

        :return: Список компьютеров в диапазоне страниц [0 ; GLPI.RANGE]
        """
        endpoint = f"{self._glpi_url}/Computer"
        headers = {
            "Session-Token": self._session_token,
            "Content-Type": "application/json"
        }
        params = {
            "range": GLPI.RANGE,
        }
        try:
            response = requests.get(endpoint, headers=headers, params=params)
            if response.status_code == 200:
                processors = response.json()
                return processors
            elif response.status_code == 206:
                print("Получена частичная информация (pagination limit)")
                processors = response.json()
                return processors
            else:
                print(f"Ошибка: {response.status_code}")
                print(response.text)
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ошибка при выполнении запроса: {e}")

    async def get_device_from_pc(self, link: str) -> list:
        """
         Возвращает список устройств компьютера

         :param link: Ссылка на конкретные устройства компьютера
         :return: Список устройств
         """

        headers = {
            "Session-Token": self._session_token,
            "Content-Type": "application/json"
        }
        params = {
            "range": GLPI.RANGE,
        }
        try:
            response = requests.get(link, headers=headers, params=params)
            if response.status_code == 200 or response.status_code == 206:
                monitors = response.json()
                return monitors
            return {}
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Ошибка при выполнении запроса: {e}")
