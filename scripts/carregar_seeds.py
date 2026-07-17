#!/usr/bin/env python3
from datetime import date, timedelta
from sqlalchemy import text
from app.config.database import SessionLocal
from app.models import Almoxarifado, Fornecedor, Lote, Medicamento, Usuario

def main():
    with SessionLocal() as session:
        try:
            session.execute(text("TRUNCATE TABLE movimentacoes, lotes, medicamentos, fornecedores, almoxarifados, usuarios RESTART IDENTITY CASCADE"))
            session.add_all([
                Fornecedor(nome="Farmais", contato="contato@farmais.com"),
                Fornecedor(nome="MedPlus", contato="vendas@medplus.com"),
                Fornecedor(nome="PharmaGen", contato="contato@pharmagen.com"),
            ])
            almoxarifados = [
                Almoxarifado(nome="Central", localizacao="Galpão A, Setor 1"),
                Almoxarifado(nome="Filial Norte", localizacao="Galpão B, Setor 2"),
                Almoxarifado(nome="Filial Sul", localizacao="Galpão C, Setor 3"),
            ]
            session.add_all(almoxarifados)
            session.flush()
            dados_medicamentos = [
                ("Paracetamol 500mg", "Paracetamol", "Eurofarma", 500),
                ("Dipirona 1g", "Dipirona Sódica", "Bayer", 500),
                ("Amoxicilina 500mg", "Amoxicilina", "GSK", 500),
                ("Losartana 50mg", "Losartana Potássica", "Medley", 500),
                ("Atorvastatina 20mg", "Atorvastatina Cálcica", "AstraZeneca", 500),
            ]
            for nome, principio, laboratorio, maximo in dados_medicamentos:
                medicamento = Medicamento(nome=nome, principio_ativo=principio, laboratorio=laboratorio, estoque_maximo=maximo)
                session.add(medicamento)
                session.flush()
                for indice in range(2):
                    session.add(Lote(medicamento_id=medicamento.id, numero_lote=f"LOTE{medicamento.id:02d}{indice:02d}", data_validade=date.today() + timedelta(days=730), quantidade=maximo // 2, almoxarifado_id=almoxarifados[indice % len(almoxarifados)].id))
            session.add(Usuario(username="admin", password_hash="pbkdf2:sha256:260000$...", role="admin"))
            session.commit()
            print("Dados de seed inseridos com sucesso via SQLAlchemy.")
        except Exception:
            session.rollback()
            raise

if __name__ == "__main__":
    main()
