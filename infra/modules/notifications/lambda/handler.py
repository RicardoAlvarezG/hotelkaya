import logging
import os
from uuid import UUID

import boto3


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

sns = boto3.client("sns")


def lambda_handler(event, context):
    reservation_id = str(UUID(str(event["reservation_id"])))
    environment = os.environ["ENVIRONMENT"]

    message = (
        "Se ha registrado una nueva reserva en HotelKaya.\n\n"
        f"Ambiente: {environment.upper()}\n"
        f"Codigo de reserva: {reservation_id}\n"
        "Estado: Registrada correctamente."
    )

    sns.publish(
        TopicArn=os.environ["TOPIC_ARN"],
        Subject=f"HotelKaya {environment.upper()} - Nueva reserva",
        Message=message,
    )

    logger.info("Notificacion de reserva publicada correctamente")

    return {"status": "published"}