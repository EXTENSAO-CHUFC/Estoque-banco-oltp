#!/usr/bin/env python3
"""Consome pedidos do Kafka e grava ENTRADA no Postgres via SQLAlchemy.
A gravação continua transacional no OLTP e é capturada pelo Debezium via WAL.
"""
import json
from datetime import datetime
from kafka import KafkaConsumer
from pydantic import ValidationError
from app.config.database import SessionLocal
from app.config.settings import settings
from app.schemas.estoque import ReabastecimentoRequest
from app.services.reabastecimento_service import ReabastecimentoService

def process_message(payload: dict) -> None:
    try:
        dados = ReabastecimentoRequest.model_validate(payload)
        with SessionLocal() as session:
            lote = ReabastecimentoService(session).processar(dados)
        print(f"[{datetime.now()}] Reabastecimento: +{dados.quantidade} unidades no lote {lote.id} (medicamento {dados.medicamento_id}). Novo estoque: {lote.quantidade}")
    except ValidationError as exc:
        print(f"Mensagem inválida: {payload}. Erro: {exc}")
    except Exception as exc:
        print(f"Erro ao processar mensagem {payload}: {exc}")

def main():
    consumer = KafkaConsumer(
        settings.kafka_topic_reabastecimento,
        bootstrap_servers=[settings.kafka_bootstrap_servers],
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        group_id="reabastecimento-group",
        value_deserializer=lambda raw: json.loads(raw.decode("utf-8")),
    )
    print(f"Consumidor iniciado. Tópico: '{settings.kafka_topic_reabastecimento}'.")
    try:
        for message in consumer:
            print(f"Mensagem recebida: {message.value}")
            process_message(message.value)
    except KeyboardInterrupt:
        print("\nDesligando o consumidor...")
    finally:
        consumer.close()

if __name__ == "__main__":
    main()
