# LDAP/Kerberos Infra (Docker)

Infraestrutura local de LDAP + Kerberos para desenvolvimento e homologacao da plataforma ESG.

## Seguranca para GitHub

- Nao versione `.env` com segredos reais.
- Copie `.env.example` para `.env` e ajuste os valores no ambiente local.
- Evite commitar certificados/chaves privadas.
- O arquivo `ldap/bootstrap/60-sync-mysql.ldif` e gerado localmente e pode conter dados internos.

## Subida local

```bash
docker compose --env-file .env up -d --build
```

## Servicos esperados

- `esg_ldap`
- `esg_phpldapadmin`
- `esg_kdc`
- `esg_kerberos_client`

## Integracao com projeto principal

- O codigo da aplicacao em `projeto_esg_python` integra com LDAP/Kerberos por variaveis de ambiente.
- Esta pasta e apenas infraestrutura, recomendada como repositorio separado.
