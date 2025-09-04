import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from .config import config
from .enrichers import DeviceDataProcessor
from .glpi import GLPI
from .ai import ExaAi
import atexit
from datetime import datetime, timedelta


class TaskScheduler:
    """
    Класс-планировщик. Используется для планирования и запуска задач (обогащения).
    """

    def __init__(self):
        """
        Инициализация класса TaskScheduler.
        """

        self.scheduler = BackgroundScheduler()
        self.job = None
        self._last_run_time = None  # когда задача последний раз выполнялась (обновляем вручную)
        self._last_run_result = [] # результаты выполнения задачи (обновляем вручную)
        self._next_run_time = None  # когда будет следующий запуск (считаем сами)
        self._interval = None       # текущее расписание интервала (timedelta)
        atexit.register(lambda: self.scheduler.shutdown())

    async def _run_task(self):
        """
        Непосредственно запускает задачу (обогащение информацией устройств).
        Получает актуальные данные из конфига.
        """

        try:
            glpi = GLPI(
                api_token=await config.get('GLPI_API_TOKEN'),
                user_name=await config.get('GLPI_USER_NAME'),
                base_url=await config.get('GLPI_BASE_URL')
            )
            exa = ExaAi(authorization_token= await config.get('AI_API_TOKEN'))
            processor = DeviceDataProcessor(glpi, exa)
            self._last_run_result = await processor.process_all_devices()
        except Exception as e:
            print(f"[TaskScheduler] Ошибка: {e}")
            self._last_run_result.append(f"[TaskScheduler] Ошибка: {e}")
            
            if self._interval:
                self._next_run_time = self._last_run_time + self._interval
        else:
            self._last_run_time = datetime.now()
            
            if self._interval:
                self._next_run_time = self._last_run_time + self._interval

    async def _get_interval(self) -> dict:
        """
        Определяет интервал между запусками задач на основе конфигурации.

        :return: Словарь с соответствующим интервалом
        """
        freq = (await config.get('FREQUENCY')).lower()
        if freq == 'час':
            return {'hours': 1}
        elif freq == 'неделю':
            return {'days': 7}
        elif freq == 'месяц':
            return {'days': 30}
        else:
            return {'days': 1}

    async def _interval_to_timedelta(self, interval_dict):
        """
        Конвертирует словарь интервала в объект timedelta.

        :param interval_dict: Интервал из _get_interval
        :return: timedelta, распаковав словарь как аргументы
        """

        return timedelta(**interval_dict)

    async def start(self):
        """
        Запускает периодическое выполнение обогащения с заданным интервалом.
        
        Инициализирует интервал выполнения, добавляет задачу в планировщик,
        вычисляет время следующего запуска и запускает планировщик.
        """

        interval = await self._get_interval()
        self._interval = await self._interval_to_timedelta(interval)
        self.job = self.scheduler.add_job(lambda: asyncio.run(self._run_task()), 'interval', **interval)
        # Изначально следующий запуск примерно через интервал после запуска scheduler
        self._next_run_time = datetime.now() + self._interval
        self.scheduler.start()

    async def start_now(self, time_config):
        """
        Немедленно запускает обогащение информацией с указанным конфигом.

        :param time_config: Словарь с конфигурацией
        :return: Список с результатами обогащения
        """

        try:
            glpi = GLPI(
                api_token=time_config.get('GLPI_API_TOKEN', None),
                user_name=time_config.get('GLPI_USER_NAME', None),
                base_url=time_config.get('GLPI_BASE_URL', None)
            )
            exa = ExaAi(authorization_token=time_config.get('AI_API_TOKEN', None))
            processor = DeviceDataProcessor(glpi, exa)
            return await processor.process_all_devices()
        except Exception as e:
            print(f"[TaskScheduler] Ошибка: {e}")
            return f"[TaskScheduler] Ошибка: {e}"


    async def reschedule(self):
        """
        Перепланирует задачу обогащение с текущего момента времени.
        
        Удаляет существующую задачу (если есть), создает новую с текущими настройками
        интервала, обновляет время следующего запуска и логирует информацию о перепланировании.
        """ 

        if self.job:
            self.job.remove()
        interval = await self._get_interval()
        self._interval = await self._interval_to_timedelta(interval)
        self.job = self.scheduler.add_job(lambda: asyncio.run(self._run_task()), 'interval', **interval)
        # При перепланировании следующий запуск с текущего момента
        self._next_run_time = datetime.now() + self._interval

    async def get_next_run_time(self):
        """
        Возвращает запланированное время следующего выполнения обогащения.
        
        :return: datetime объекта времени следующего запуска
        """
        return self._next_run_time

    async def get_last_run_time(self):
        """
        Возвращает время последнего выполнения обогащения.
        
        :return: datetime объекта времени последнего запуска или None, если задача еще не выполнялась
        """

        return self._last_run_time
    
    async def get_last_run_result(self):
        """
        Возвращает результаты последнего выполнения обогащения в виде строки.
        
        :return: Строка с результатами выполнения, объединенными через перенос строки
        """

        return '\n'.join(self._last_run_result)


scheduler = TaskScheduler()