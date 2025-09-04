from openai import OpenAI
from abc import abstractmethod, ABC
from .prompts import SOUNDCARD_PROMPT, PROCESSOR_PROMPT, GRAPHIC_CARD_PROMPT, NETWORK_CARD_PROMPT, HARD_DRIVE_PROMPT, MONITOR_PROMPT
import json
import requests


class AI(ABC):
    """
    Абстрактный класс, описывающий методы обогащения информации об устройствах на основе ответов AI.
    """

    @abstractmethod
    async def get_monitor_json(self, monitor_data: str) -> dict:
        """
        Отправляет данные о мониторе в AI и получает структурированный JSON.
        :param monitor_data: Основная информация о мониторе
        :return: JSON с параметрами монитора
        """
        pass

    @abstractmethod
    async def get_processor_json(self, processor_data: str) -> dict:
        """
        Отправляет данные о процессоре в AI и получает структурированный JSON.
        :param processor_data: Основная информация о процессоре
        :return: JSON с параметрами процессора
        """
        pass

    @abstractmethod
    async def get_hard_drive_json(self, hard_drive_data: str) -> dict:
        """
        Отправляет данные о жестком диске в AI и получает структурированный JSON.
        :param hard_drive_data: Основная информация о жестком диске
        :return: JSON с параметрами жесткого диска
        """
        pass

    @abstractmethod
    async def get_network_card_json(self, network_card_data: str) -> dict:
        """
        Отправляет данные о сетевой карте в AI и получает структурированный JSON.
        :param network_card_data: Основная информация о сетевой карте
        :return: JSON с параметрами сетевой карты
        """
        pass

    @abstractmethod
    async def get_graphic_card_json(self, video_card_data: str) -> dict:
        """
        Отправляет данные о видеокарте в AI и получает структурированный JSON.
        :param video_card_data: Основная информация о видеокарте
        :return: JSON с параметрами видеокарты
        """
        pass

    @abstractmethod
    async def get_soundcard_json(self, soundcard_data: str) -> dict:
        """
        Отправляет данные о звуковой карте в AI и получает структурированный JSON.
        :param soundcard_data: Основная информация о звуковой карте
        :return: JSON с параметрами звуковой карты
        """
        pass


class GigaChat(AI):
    """
    Класс, реализующий обогащение информации об устройствах с помощью GigaChat.
    """

    def __init__(self, rquid, authorization_key):
        """
        Инициализация класса GigaChat.

        :param rquid: Уникальный идентификатор запроса. Значение должно соответствовать регулярному выражению (([0-9a-fA-F-]){36})
        :param authorization_key: Передается в запросе на получение Access token
        """
        self.rquid = rquid
        self.authorization_key = authorization_key
        self._access_token = self._get_token()

    def _get_token(self):
        """
        Метод для получения access_token. Используется при отправке запросов GigaChat
        """

        url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        payload = 'scope=GIGACHAT_API_PERS'

        headers = {
            'RqUID': f'{self.rquid}',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Authorization': f'Bearer {self.authorization_key}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            return response_data['access_token']
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении токена: {e}")

    async def get_monitor_json(self, monitor_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": MONITOR_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о мониторе: {monitor_data}"
                }
            ]
        })
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных монитора: {e}")

    async def get_processor_json(self, processor_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": PROCESSOR_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о процессоре: {processor_data}"
                }
            ]
        })

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных процессора: {e}")

    async def get_hard_drive_json(self, hard_drive_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": HARD_DRIVE_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о жестком диске: {hard_drive_data}"
                }
            ]
        })

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных жесткого диска: {e}")

    async def get_network_card_json(self, network_card_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": NETWORK_CARD_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о сетевой карте: {network_card_data}"
                }
            ]
        })

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных сетевой карты: {e}")

    async def get_graphic_card_json(self, video_card_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": GRAPHIC_CARD_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о видеокарте: {video_card_data}"
                }
            ]
        })

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных видеокарты: {e}")

    async def get_soundcard_json(self, soundcard_data):
        url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

        payload = json.dumps({
            "model": "GigaChat-2",
            "stream": False,
            "update_interval": 0,
            "messages": [
                {
                    "role": "system",
                    "content": SOUNDCARD_PROMPT},
                {
                    "role": "user",
                    "content": f"Вот данные о звуковой карте: {soundcard_data}"
                }
            ]
        })

        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self._access_token}'
        }

        try:
            response = requests.request("POST", url, headers=headers, data=payload, verify=False)
            response_data = response.json()
            content = response_data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            raise RuntimeError(f"Ошибка при получении данных звуковой карты: {e}")


class ExaAi(AI):
    """
    Класс, реализующий обогащение информации об устройствах на основе веб-поиска с помощью ExaAI.
    """

    def __init__(self, authorization_token):
        """
        Инициализация класса ExaAi.

        :param authorization_token: Токен для работы с Exa API
        """
        self.authorization_token = authorization_token

    async def get_monitor_json(self, monitor_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )

        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": MONITOR_PROMPT},
                          {"role": "user", "content": f"Вот данные о мониторе: {monitor_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            data = json.loads(json_content)
            return data
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, монитор: {e}")

    async def get_processor_json(self, processor_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )

        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": PROCESSOR_PROMPT},
                          {"role": "user", "content": f"Вот данные о процессоре: {processor_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            data = json.loads(json_content)
            return data
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, процессор: {e}")

    async def get_hard_drive_json(self, hard_drive_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )
        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": HARD_DRIVE_PROMPT},
                          {"role": "user", "content": f"Вот данные о жестком диске: {hard_drive_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            data = json.loads(json_content)
            return data
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, жесткий диск: {e}")

    async def get_network_card_json(self, network_card_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )
        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": NETWORK_CARD_PROMPT},
                          {"role": "user", "content": f"Вот данные о сетевой карте: {network_card_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            data = json.loads(json_content)
            return data
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, сетевая карта: {e}")

    async def get_graphic_card_json(self, video_card_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )
        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": GRAPHIC_CARD_PROMPT},
                          {"role": "user", "content": f"Вот данные о видеокарте: {video_card_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            data = json.loads(json_content)
            return data
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, видеокарта: {e}")

    async def get_soundcard_json(self, soundcard_data):
        client = OpenAI(
            base_url="https://api.exa.ai",
            api_key=f"{self.authorization_token}",
        )
        try:
            completion = client.chat.completions.create(
                model="exa",
                messages=[{"role": "system",
                           "content": SOUNDCARD_PROMPT},
                          {"role": "user", "content": f"Вот данные о звуковой карте: {soundcard_data} "}]
            )

            json_content = completion.choices[0].message.content.strip('```json\n').strip('```').strip()
            return json.loads(json_content)
        except Exception as e:
            raise RuntimeError(f"Ошибка обогащения ExaAI, звуковая карта: {e}")
