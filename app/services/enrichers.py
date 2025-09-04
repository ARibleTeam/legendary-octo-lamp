import asyncio
from .glpi import GLPI
from .ai import AI
from abc import abstractmethod, ABC
import json
import time


class DeviceDataProcessor:
    """
    Класс-оркестр, использует классы-обогатители для каждого типа устройств.
    Реализует метод для информационного обогащения устройств.
    """

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса DeviceDataProcessor.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai
        self._enrichers = {
            MonitorEnricher.DEVICE_TYPE: MonitorEnricher(self._glpi, self._ai),
            ProcessorEnricher.DEVICE_TYPE: ProcessorEnricher(self._glpi, self._ai),
            HardDriveEnricher.DEVICE_TYPE: HardDriveEnricher(self._glpi, self._ai),
            NetworkCardEnricher.DEVICE_TYPE: NetworkCardEnricher(self._glpi, self._ai),
            GraphicCardEnricher.DEVICE_TYPE: GraphicCardEnricher(self._glpi, self._ai),
            SoundCardEnricher.DEVICE_TYPE: SoundCardEnricher(self._glpi, self._ai),
            # При необходимости добавить новые обогатители
        }

    async def process_all_devices(self) -> list:
        """
        Основной метод для запуска информационного обогащения устройств.

        :return: Список, результаты обогащения устройств.
        """

        results = []
        for device_type, enricher in self._enrichers.items():
            try:
                devices = await self._glpi.get_devices(device_type)
                for device in devices:
                    try:
                        status = await enricher.enrich(device)
                        if status is None:
                            print(f'Устройство типа {device_type} пропущено, т.к комментарий заполнен!')
                            results.append(f'Устройство типа {device_type} пропущено, т.к комментарий заполнен!')
                        elif status:
                            print(f'Устройство типа {device_type} обогащено!')
                            results.append(f'Устройство типа {device_type} обогащено!')
                        else:
                            print(f'Устройство типа {device_type} не обогащено. Получен статус неуспешной записи!')
                            results.append(f'Устройство типа {device_type} не обогащено. Получен статус неуспешной записи!')
                    except Exception as e:
                        print(f"Произошла ошибка при обогащении устройства типа {device_type}, {e}")
                        results.append(f"Произошла ошибка при обогащении устройства типа {device_type}, {e}")
                    await asyncio.sleep(0.5)
            except Exception as e:
                print(f"Ошибка при получении устройств типа {device_type}, {e}")
                results.append(f"Ошибка при получении устройств типа {device_type}, {e}")    
        return results


class Enricher(ABC):
    """
    Абстрактный класс, описывает метод обогащения информации об устройствах в GLPI с использованием AI.
    """

    @abstractmethod
    async def enrich(self, device_data):
        """
        Основной метод для обогащения информации по устройству.

        :param device_data: Данные об устройстве из GLPI
        :return: True, если данные были успешно записаны, False в случае неудачи, None если устройство пропущено.
        """
        pass


class MonitorEnricher(Enricher):
    """
    Класс для обогащения информации о мониторах в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'Monitor'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса MonitorEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, monitor: dict) -> bool | None:
        """
        Основной метод для обогащения информации по монитору.

        :param monitor: Данные о мониторе из GLPI
        :return: True, если данные были успешно записаны, False в случае неудачи, None если устройство пропущено
        """

        try:
            if not monitor['comment']:
                monitor_info = await self._fetch_monitor_info(monitor)
                prepared_data = await self._prepare_data(monitor_info)
                return await self._glpi.update_item_data(MonitorEnricher.DEVICE_TYPE, monitor['id'], prepared_data)
        except Exception as e:
            raise RuntimeError('Ошибка при обогащении монитора') from e

    async def _fetch_monitor_info(self, monitor: dict) -> dict:
        """
        Возвращает JSON с информацией о мониторе, сгенерированной AI.

        :param monitor: Данные о мониторе из GLPI
        :return: JSON объект
        """
        model = await self._glpi.get_monitor_model(monitor['id'])
        return await self._ai.get_monitor_json(f"{monitor['name']} {model}")

    async def _prepare_data(self, monitor_info: dict) -> dict:
        """
        Подготавливает данные монитора для отправки в GLPI.

        :param monitor_info: Информация о мониторе от AI
        :return: Словарь с подготовленными данными
        """
        return {
            "input": {
                "size": monitor_info.get("Диагональ (in)", "0.00"),
                "have_micro": 1 if monitor_info.get("Микрофон", "нет") == "да" else 0,
                "have_speaker": 1 if monitor_info.get("Колонки", "нет") == "да" else 0,
                "have_pivot": 1 if monitor_info.get("Поворачивается", "нет") == "да" else 0,
                "have_subd": 1 if monitor_info.get("Sub-D", "нет") == "да" else 0,
                "have_bnc": 1 if monitor_info.get("BNC", "нет") == "да" else 0,
                "have_dvi": 1 if monitor_info.get("DVI", "нет") == "да" else 0,
                "have_hdmi": 1 if monitor_info.get("HDMI", "нет") == "да" else 0,
                "have_displayport": 1 if monitor_info.get("DisplayPort", "нет") == "да" else 0,
                "comment": json.dumps(monitor_info, indent=4, ensure_ascii=False)
            }
        }


class ProcessorEnricher(Enricher):
    """
    Класс для обогащения информации о процессорах в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'DeviceProcessor'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса ProcessorEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, processor: dict) -> bool:
        """
        Основной метод для обогащения информации по процессору.

        :param processor: Данные о процессоре из GLPI
        :return: True, если данные были успешно записаны, False в случае ошибки
        """
        try:
            if not processor['comment']:
                processor_info = await self._fetch_processor_info(processor)
                prepared_data = await self._prepare_data(processor_info, processor)
                return await self._glpi.update_item_data(ProcessorEnricher.DEVICE_TYPE, processor['id'], prepared_data)
        except Exception as e:
            raise RuntimeError('Ошибка при обогащении процессора') from e

    async def _fetch_processor_info(self, processor: dict) -> dict:
        """
        Возвращает JSON с информацией о процессоре, сгенерированной AI.

        :param processor: Данные о процессоре из GLPI
        :return: JSON объект
        """
        return await self._ai.get_processor_json(f"{processor['designation']}")

    async def _prepare_data(self, processor_info: dict, processor: dict) -> dict:
        """
        Подготавливает данные процессора для отправки в GLPI.

        :param processor_info: Информация о процессоре от AI
        :return: Словарь с подготовленными данными
        """
        nbcores, nbthreads = await self._find_processor_data_from_computers(processor)

        return {
            "input": {
                "nbcores_async default": nbcores,
                "nbthreads_async default": nbthreads,
                "comment": json.dumps(processor_info, indent=4, ensure_ascii=False)
            }
        }

    async def _find_processor_data_from_computers(self, processor):
        """
        Возвращает количество ядер и потоков процессора.

        :param processor: Информация о процессоре из GLPI
        :return: Количество ядер, количество потоков
        """
        computers = await self._glpi.get_computers_info()
        for computer in computers:
            links = computer['links']
            for link in links:
                if 'Item_DeviceProcessor' == link['rel']:
                    pc_processor = await self._glpi.get_device_from_pc(link['href'])[0]
                    if pc_processor['id'] == processor['id']:
                        return pc_processor['nbcores'], pc_processor['nbthreads']
        raise RuntimeError(f"Процессор не используется, {processor['id']}, {processor['designation']}")


class HardDriveEnricher(Enricher):
    """
    Класс для обогащения информации о жестких дисках в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'DeviceHardDrive'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса HardDriveEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, hard_drive: dict) -> bool:
        """
        Основной метод для обогащения информации по жесткому диску.

        :param hard_drive: Данные о жестком диске из GLPI
        :return: True, если данные были успешно записаны, False в случае ошибки
        """
        try:
            if not hard_drive['comment']:
                hard_drive_info = await self._fetch_hard_drive_info(hard_drive)
                prepared_data = await self._prepare_data(hard_drive_info, hard_drive)
                return await self._glpi.update_item_data(HardDriveEnricher.DEVICE_TYPE, hard_drive['id'], prepared_data)
        except Exception as e:
            raise RuntimeError('Ошибка при обогащении жесткого диска') from e

    async def _fetch_hard_drive_info(self, hard_drive: dict) -> dict:
        """
        Возвращает JSON с информацией о жестком диске, сгенерированной AI.

        :param hard_drive: Данные о жестком диске из GLPI
        :return: JSON объект
        """
        return await self._ai.get_hard_drive_json(f"{hard_drive['designation']}")

    async def _prepare_data(self, hard_drive_info: dict, hard_drive: dict) -> dict:
        """
        Подготавливает данные жесткого диска для отправки в GLPI.

        :param hard_drive_info: Информация о процессоре от AI
        :param hard_drive: Данные о жестком диске из GLPI
        :return: Словарь с подготовленными данными
        """
        capacity_default = await self._find_hard_drive_capacity_from_computers(hard_drive)
        capacity_default = capacity_default if capacity_default else 0

        return {
            "input": {
                "capacity_default": capacity_default,
                "cache": hard_drive_info.get('Кэш (Мб)', None),
                "rpm": hard_drive_info.get('Обороты в минуту', None),
                "comment": json.dumps(hard_drive_info, indent=4, ensure_ascii=False)
            }
        }

    async def _find_hard_drive_capacity_from_computers(self, hard_drive):
        """
        Возвращает емкость жесткого диска.

        :param hard_drive: Данные о жестком диске из GLPI
        :return: Количество ядер, количество потоков
        """
        computers = await self._glpi.get_computers_info()
        for computer in computers:
            links = computer['links']
            for link in links:
                if 'Item_DeviceHardDrive' == link['rel']:
                    pc_hard_drives = await self._glpi.get_device_from_pc(link['href'])
                    for pc_hard_drive in pc_hard_drives:
                        if pc_hard_drive['id'] == hard_drive['id']:
                            return pc_hard_drive['capacity']
        return None


class NetworkCardEnricher(Enricher):
    """
    Класс для обогащения информации о сетевых картах в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'DeviceNetworkCard'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса NetworkCardEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, network_card: dict) -> bool:
        """
        Основной метод для обогащения информации по сетевым картам.

        :param network_card: Данные о сетевой карте из GLPI
        :return: True, если данные были успешно записаны, False в случае ошибки
        """
        try:
            if not network_card['comment']:
                network_card_info = await self._fetch_network_card_info(network_card)
                prepared_data = await self._prepare_data(network_card_info, network_card)
                return await self._glpi.update_item_data(NetworkCardEnricher.DEVICE_TYPE, network_card['id'], prepared_data)
        except Exception as e:
            raise RuntimeError('Ошибка при обогащении сетевой карты') from e

    async def _fetch_network_card_info(self, network_card: dict) -> dict:
        """
        Возвращает JSON с информацией о сетевой карте, сгенерированной AI.

        :param network_card: Данные о сетевой карте из GLPI
        :return: JSON объект
        """
        return await self._ai.get_network_card_json(f"{network_card['designation']}")

    async def _prepare_data(self, network_card_info: dict, network_card: dict) -> dict:
        """
        Подготавливает данные сетевой карты для отправки в GLPI.

        :param network_card_info: Информация о сетевой карте от AI
        :param network_card: Данные о сетевой карте из GLPI
        :return: Словарь с подготовленными данными
        """
        mac_default = await self._find_network_card_mac_from_computers(network_card)
        mac_default = mac_default if mac_default else None

        return {
            "input": {
                "mac_default": mac_default,
                "bandwidth": network_card_info.get('Скорость передачи данных (Мбит/с)', None),
                "comment": json.dumps(network_card_info, indent=4, ensure_ascii=False)
            }
        }

    async def _find_network_card_mac_from_computers(self, network_card: dict) -> str:
        """
        Возвращает мак-адрес сетевой карты.

        :param network_card: Данные о сетевой карте из GLPI
        :return: мак-адрес
        """
        computers = await self._glpi.get_computers_info()
        for computer in computers:
            links = computer['links']
            for link in links:
                if 'Item_DeviceNetworkCard' == link['rel']:
                    pc_network_cards = await self._glpi.get_device_from_pc(link['href'])
                    for pc_network_card in pc_network_cards:
                        if pc_network_card['devicenetworkcards_id'] == network_card['id']:
                            return pc_network_card['mac']
        return None


class GraphicCardEnricher(Enricher):
    """
    Класс для обогащения информации о видеокартах в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'DeviceGraphicCard'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса GraphicCardEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, graphic_card: dict) -> bool:
        """
        Основной метод для обогащения информации по видеокартам.

        :param graphic_card: Данные о видеокарте из GLPI
        :return: True, если данные были успешно записаны, False в случае ошибки
        """

        try:
            if not graphic_card['comment']:
                graphic_card_info = await self._fetch_graphic_card_info(graphic_card)
                prepared_data = await self._prepare_data(graphic_card_info, graphic_card)
                return await self._glpi.update_item_data(GraphicCardEnricher.DEVICE_TYPE, graphic_card['id'], prepared_data)
        except Exception as e:
            raise RuntimeError(f'Ошибка при обогащении видеокарты: {e}')

    async def _fetch_graphic_card_info(self, graphic_card: dict) -> dict:
        """
        Возвращает JSON с информацией о видеокарте, сгенерированной AI.

        :param graphic_card: Данные о видеокарте из GLPI
        :return: JSON объект
        """
        return await self._ai.get_graphic_card_json(f"{graphic_card['designation']}")

    async def _prepare_data(self, graphic_card_info: dict, graphic_card: dict) -> dict:
        """
        Подготавливает данные видеокарты для отправки в GLPI.

        :param graphic_card_info: Информация о видеокарте от AI
        :param graphic_card: Данные о видеокарте из GLPI
        :return: Словарь с подготовленными данными
        """
        memory = await self._find_graphic_card_memory_from_computers(graphic_card)
        memory = memory if memory else 0

        return {
            "input": {
                "memory_async default": memory,
                "chipset": graphic_card_info.get('Чипсет', None),
                "comment": json.dumps(graphic_card_info, indent=4, ensure_ascii=False)
            }
        }

    async def _find_graphic_card_memory_from_computers(self, network_card: dict) -> str:
        """
        Возвращает память (мб) видеокарты.

        :param network_card: Данные о видеокарте из GLPI
        :return: память
        """
        computers = await self._glpi.get_computers_info()
        for computer in computers:
            links = computer['links']
            for link in links:
                if 'Item_DeviceGraphicCard' == link['rel']:
                    pc_network_cards = await self._glpi.get_device_from_pc(link['href'])
                    for pc_network_card in pc_network_cards:
                        if pc_network_card['devicegraphiccards_id'] == network_card['id']:
                            return pc_network_card['memory']
        return None


class SoundCardEnricher(Enricher):
    """
    Класс для обогащения информации о звуковых картах в GLPI с использованием AI.
    """

    DEVICE_TYPE = 'DeviceSoundCard'

    def __init__(self, glpi: GLPI, ai: AI):
        """
        Инициализация класса SoundCardEnricher.

        :param glpi: Объект для работы с GLPI
        :param ai: Объект для работы с AI
        """
        self._glpi = glpi
        self._ai = ai

    async def enrich(self, sound_card: dict) -> bool:
        """
        Основной метод для обогащения информации по звуковым картам.

        :param sound_card: Данные о звуковой карте из GLPI
        :return: True, если данные были успешно записаны, False в случае ошибки
        """
        try:
            if not sound_card['comment'] or sound_card['comment'] == sound_card['designation']:
                sound_card_info = await self._fetch_sound_card_info(sound_card)
                prepared_data = await self._prepare_data(sound_card_info)
                return await self._glpi.update_item_data(SoundCardEnricher.DEVICE_TYPE, sound_card['id'], prepared_data)
        except Exception as e:
            raise RuntimeError('Ошибка при обогащении звуковой карты') from e

    async def _fetch_sound_card_info(self, sound_card: dict) -> dict:
        """
        Возвращает JSON с информацией о звуковой карте, сгенерированной AI.

        :param sound_card: Данные о звуковой карте из GLPI
        :return: JSON объект
        """
        return await self._ai.get_soundcard_json(f"{sound_card['designation']}")

    async def _prepare_data(self, sound_card_info: dict) -> dict:
        """
        Подготавливает данные звуковой карты для отправки в GLPI.

        :param sound_card_info: Информация о звуковой карте от AI
        :return: Словарь с подготовленными данными
        """

        return {
            "input": {
                "type": sound_card_info.get('Тип', None),
                "comment": json.dumps(sound_card_info, indent=4, ensure_ascii=False)
            }
        }
