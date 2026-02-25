from staging_routes.ai import GPT_API_KEY
from openai import OpenAI

gpt_model = OpenAI(
  api_key=GPT_API_KEY,
  organization='org-S3zGYVFSa0ychxMafH6opENw',
  project='proj_p7kGay1XcXfaUISRhGoJFXTO',
)

