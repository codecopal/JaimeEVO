from models.gpt_models import gpt_model
from models.system_prompts import system_prompt_gpt_ttars


def lectura_gpt_instrucciones_tt_ars(mensajes_instrucciones):
        # CONSULTA DE GPT
    result = gpt_model.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt_gpt_ttars},
            {"role": "user", "content": mensajes_instrucciones}
        ]
    )
    response = result.choices[0].message.content
    return response

