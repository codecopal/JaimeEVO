from google.oauth2.service_account import Credentials
import gspread
import asyncio

from tools.tools_tiempo import get_actual_date,get_actual_time
from staging_routes.planillas_routes import SERVICE_ACCOUNT_JAIME_CUIT_REVIEW_FILE


def conectar_sheet_comprobantes(spreadsheeet_id):
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    creds_db = Credentials.from_service_account_file(SERVICE_ACCOUNT_JAIME_CUIT_REVIEW_FILE,scopes=SCOPES)
    agc_db = gspread.authorize(creds_db)

    spreadsheet_draft = agc_db.open_by_key(spreadsheeet_id)

    return spreadsheet_draft 

