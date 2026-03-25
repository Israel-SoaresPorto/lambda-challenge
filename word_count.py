import json
import urllib.parse
import boto3
import os

# Inicializa os clientes do S3 e do SNS fora do handler
s3_client = boto3.client('s3')
sns_client = boto3.client('sns')

# Pega o ARN do Tópico SNS a partir das variáveis de ambiente do Lambda
# (Exemplo de ARN: arn:aws:sns:us-east-1:123456789012:MeuTopicoDeAvisos)
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN')

def lambda_handler(event, context):
    try:
        # Extrai o nome do bucket e o caminho do arquivo
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'], encoding='utf-8')
        
        # Faz o download e lê o arquivo do S3
        response = s3_client.get_object(Bucket=bucket, Key=key)
        text_content = response['Body'].read().decode('utf-8')
        
        # Conta as palavras
        word_count = len(text_content.split())
        
        # Prepara a mensagem para o e-mail
        subject = f"Resultado: Contagem de palavras do arquivo {key}"
        message = (
            f"O arquivo '{key}' acabou de ser processado'.\n"
            f"Total de palavras encontradas: {word_count}"
        )
        
        # Envia a mensagem para o tópico SNS (que dispara o e-mail)
        if SNS_TOPIC_ARN:
            sns_client.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject=subject,
                Message=message
            )
            print("Notificação enviada com sucesso para o SNS.")
        else:
            print("Aviso: Variável de ambiente SNS_TOPIC_ARN não configurada. E-mail não enviado.")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Processamento e notificação realizados com sucesso',
                'file': key,
                'word_count': word_count
            })
        }
        
    except s3_client.exceptions.NoSuchKey:
        print(f"Erro: O arquivo '{key}' não foi encontrado.")
        return {'statusCode': 404, 'body': 'Arquivo não encontrado.'}
        
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {str(e)}")
        return {'statusCode': 500, 'body': 'Erro interno ao processar o arquivo.'}