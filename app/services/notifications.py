import json
import logging
import os

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError


logger = logging.getLogger(__name__)


def notify_reservation_created(reservation_id):
    function_name = os.getenv(
        "NOTIFICATION_FUNCTION_NAME", ""
    ).strip()

    if not function_name:
        return False

    try:
        client = boto3.client(
            "lambda",
            region_name=(
                os.getenv("AWS_REGION")
                or os.getenv("AWS_DEFAULT_REGION")
            ),
            config=Config(
                connect_timeout=2,
                read_timeout=3,
                retries={
                    "mode": "standard",
                    "total_max_attempts": 1,
                },
            ),
        )

        response = client.invoke(
            FunctionName=function_name,
            InvocationType="Event",
            Payload=json.dumps(
                {"reservation_id": str(reservation_id)}
            ).encode("utf-8"),
        )

        if response.get("StatusCode") != 202:
            logger.warning(
                "Lambda no acepto la notificacion de reserva."
            )
            return False

    except (BotoCoreError, ClientError) as error:
        logger.warning(
            "No se pudo notificar la reserva: %s",
            type(error).__name__,
        )
        return False

    logger.info("Notificacion de reserva aceptada por Lambda.")
    return True