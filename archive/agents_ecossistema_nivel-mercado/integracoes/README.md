# Integracoes oficiais preparadas, sem conta real

Adaptadores em `app/nivel_mercado.py`: Meta Ads, Google Ads, WhatsApp
Cloud, gateway de pagamento e CRM. Todos nascem dry-run, nao chamam rede,
redigem segredo, geram chave de idempotencia, respeitam limite local de
taxa compartilhado entre instancias e bloqueiam acao sensivel, inclusive
disfarcada em camelCase, separador, leet, homoglifo ou ingles, sem
aprovacao especifica do Thomas. Sensivel aprovado so prepara dry-run,
nunca executa nesta camada.

Variaveis esperadas, apenas nomes, valor nunca no repositorio:
META_ACCESS_TOKEN, META_AD_ACCOUNT_ID, GOOGLE_ADS_DEVELOPER_TOKEN,
GOOGLE_ADS_CUSTOMER_ID, WHATSAPP_CLOUD_TOKEN, WHATSAPP_PHONE_NUMBER_ID,
GATEWAY_SECRET_KEY, CRM_API_KEY.

Webhook: verificacao HMAC SHA256 implementada e testada com segredo de
teste. Ligar conta real exige sim especifico do Thomas, credencial em
cofre, escopo minimo, cliente dono do ativo e piloto supervisionado.
