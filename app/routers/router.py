from typing import Annotated
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import Field
from app.services.config import Config, config
from app.services.scheduler import scheduler

router  = APIRouter()

templates = Jinja2Templates(directory="templates")
router.mount("/static", StaticFiles(directory="static"), name="static")

@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """
    Возвращает главную страницу приложения с динамическими конфигурационными данными.

    Загружает все конфигурационные данные из системы и отображает их в шаблоне index.html.
    В случае ошибки отображается страница error.html с сообщением об ошибке.

    param: request: Объект запроса FastAPI, необходимый для шаблонизации.

    :return: Ответ в виде HTML-страницы:
            - index.html с конфигурационными данными при успехе
            - error.html с сообщением об ошибке при неудаче
    """
    try:
        config_data = await config.get_all()
        config_data.update({"request": request})
        return templates.TemplateResponse("index.html", config_data)
    except Exception as e:
        print(f'[/] Ошибка: {e}')
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_message": str(e)
        })    


@router.post("/submit")
async def handle_form(
    request: Request,
    glpi_api_token: str = Form(...),
    glpi_user_name: str = Form(...),
    glpi_base_url: str = Form(...),
    ai_api_token: str = Form(...),
    frequency: str = Form(...)
):
    """
    Обрабатывает отправку формы с настройками конфига.

    Сохраняет переданные параметры конфигурации и перенастраивает расписание задач.
    Проверяет корректность значения частоты запуска.

    param: request: Объект запроса FastAPI
    param: glpi_api_token: API-токен для GLPI системы
    param: glpi_user_name: Имя пользователя GLPI
    param: glpi_base_url: Базовый URL GLPI системы
    param: ai_api_token: API-токен для AI сервиса
    param: frequency: Частота запуска задач (час/день/неделю/месяц)

    :return: Ответ в виде HTML-страницы:
            - success.html при успешном сохранении
            - error.html с сообщением при ошибке валидации или сохранения
    """
    try:
        if frequency not in ['час', 'день', 'неделю', 'месяц']:
            return templates.TemplateResponse("error.html", {
                "request": request,
                "error_message": "Неверное значение частоты запуска!"
            })

        await config.save_config({
                "GLPI_API_TOKEN": glpi_api_token,
                "GLPI_USER_NAME": glpi_user_name,
                "GLPI_BASE_URL": glpi_base_url,
                "AI_API_TOKEN": ai_api_token,
                "FREQUENCY": frequency,
            })

        await scheduler.reschedule()

        return templates.TemplateResponse("success.html", {"request": request})
    except Exception as e:
        print(f'[/submit] Ошибка: {e}')
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_message": str(e)
        })
    
@router.get("/status")
async def status(request: Request):
    """
    Отображает текущий статус выполнения задач и расписание.

    Показывает информацию о последнем выполнении, следующем запланированном запуске
    и результаты последнего выполнения задач.

    param: request: Объект запроса FastAPI

    :return: HTML-страница:
            - task_status.html с данными о статусе задач
            - error.html с сообщением об ошибке при возникновении проблем
    """
    try:
        
        context = {
            "request": request,
            'next_run': await scheduler.get_next_run_time(),
            'last_run': await scheduler.get_last_run_time(),
            'last_logs': await scheduler.get_last_run_result()
        }

        return templates.TemplateResponse("task_status.html", context)
    except Exception as e:
        print(f'[/status] Ошибка: {e}')
        return templates.TemplateResponse("error.html", {
            "request": request,
            "error_message": str(e)
        })   


@router.post("/run")
async def run_enrich(
    glpi_api_token: Annotated[str, Form(...)],
    glpi_user_name: Annotated[str, Form(...)],
    glpi_base_url: Annotated[str, Form(...)],
    ai_api_token: Annotated[str, Form(...)],
):
    """
    Запускает немедленное выполнение процесса обогащения данных.

    Сохраняет переданные параметры конфигурации и запускает задачу вручную.
    Использует частоту "час" по умолчанию для сохранения конфигурации.

    param: glpi_api_token: API-токен для доступа к GLPI
    param: glpi_user_name: Имя пользователя GLPI
    param: glpi_base_url: Базовый URL системы GLPI
    param: ai_api_token: API-токен для сервиса AI

    :return: JSON-ответ с результатами выполнения:
            - {"status": "success", "results": ...} при успешном выполнении
            - {"status": "failure", "message": ...} при возникновении ошибки
    """
    try:

        new_config = {
            "GLPI_API_TOKEN": glpi_api_token,
            "GLPI_USER_NAME": glpi_user_name,
            "GLPI_BASE_URL": glpi_base_url,
            "AI_API_TOKEN": ai_api_token,
            "FREQUENCY": "час", # значение по умолчанию
        }
        
        results = await scheduler.start_now(new_config)

        return {
            "status": "success",
            "results": results
        }
    except Exception as e:
        print(f'[/run] Ошибка: {e}')
        return {
            "status": f"failure",
            "message": f"Ошибка: {e}"
        }