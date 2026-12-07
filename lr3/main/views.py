
from .activity import activity_logger
from django.shortcuts import render, redirect

from .models import Credentials
from .forms import CredentialsForm
from .exceptions import (
    RecordNotFoundError,
    InvalidRequestMethodError,
    InvalidRecordDataError
)


def get_page(request):
    return render(
        request,
        "main/page.html",
        get_page_context()
    )


def get_page_context(error=None, form=None):
    return {
        "records": Credentials.objects.all(),
        "activity_logs": activity_logger.get_logs(),
        "activity_stats": activity_logger.get_statistics(),
        "error": error,
        "form": form
    }


def add_record(request):
    try:
        if request.method != "POST":
            raise InvalidRequestMethodError(
                "Добавление доступно только через POST"
            )

        form = CredentialsForm(request.POST)

        if not form.is_valid():
            raise InvalidRecordDataError(
                "Переданы некорректные данные"
            )

        record = form.save()
        activity_logger.log('ADD', record.id)

        return redirect('home')

    except InvalidRequestMethodError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=405
        )

    except InvalidRecordDataError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error), form=form),
            status=400
        )


def update_record(request):
    try:
        if request.method != "POST":
            raise InvalidRequestMethodError(
                "Обновление доступно только через POST"
            )

        record_id = request.POST.get('id')
        record = get_record_or_raise(record_id)

        form = CredentialsForm(
            request.POST,
            instance=record
        )

        if not form.is_valid():
            raise InvalidRecordDataError(
                "Переданы некорректные данные"
            )

        record = form.save()
        activity_logger.log('UPDATE', record.id)

        return redirect('home')

    except InvalidRequestMethodError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=405
        )

    except RecordNotFoundError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=404
        )

    except InvalidRecordDataError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(
                error=str(error),
                form=locals().get('form')
            ),
            status=400
        )


def delete_record(request):
    try:
        if request.method != "POST":
            raise InvalidRequestMethodError(
                "Удаление доступно только через POST"
            )

        record_id = request.POST.get('id')
        record = get_record_or_raise(record_id)

        activity_logger.log('DELETE', record.id)
        record.delete()

        return redirect('home')

    except InvalidRequestMethodError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=405
        )

    except RecordNotFoundError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=404
        )

    except InvalidRecordDataError as error:
        return render(
            request,
            "main/page.html",
            get_page_context(error=str(error)),
            status=400
        )


def get_record_or_raise(record_id):
    try:
        return Credentials.objects.get(id=record_id)

    except Credentials.DoesNotExist:
        raise RecordNotFoundError(
            f"Запись с ID {record_id} не найдена"
        )

    except (ValueError, TypeError):
        raise InvalidRecordDataError(
            "Некорректный ID записи"
        )
