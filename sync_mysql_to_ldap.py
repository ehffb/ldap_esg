import sys
import os
import mysql.connector
from pathlib import Path

# Allows running this sync script from any machine without hardcoded local paths.
PROJECT_ROOT = Path(
    os.getenv('ESG_PROJECT_ROOT', Path(__file__).resolve().parents[1] / 'projeto_esg_python')
).resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import DB_CONFIG

BASE_DN = os.getenv('LDAP_BASE_DN', 'dc=suaempresa,dc=local')
PEOPLE_DN = f'ou=People,{BASE_DN}'
DEFAULT_PASSWORD = os.getenv('LDAP_SYNC_DEFAULT_PASSWORD', 'change_me_ldap_user_password')

MYSQL_CONNECTOR_KEYS = {
    'host',
    'port',
    'user',
    'password',
    'database',
    'charset',
    'collation',
    'autocommit',
    'consume_results',
    'connection_timeout',
    'client_flags',
    'use_pure',
    'get_warnings',
    'raise_on_warnings',
    'compress',
    'buffered',
    'auth_plugin',
    'ssl_ca',
    'ssl_cert',
    'ssl_key',
    'ssl_cipher',
    'ssl_verify_cert',
    'ssl_disabled',
    'tls_versions',
    'unix_socket',
}

def _is_usable_value(value):
    return value is not None and not (isinstance(value, str) and value.strip() == '')


mysql_config = {key: value for key, value in DB_CONFIG.items() if key in MYSQL_CONNECTOR_KEYS and _is_usable_value(value)}

conn = mysql.connector.connect(**mysql_config)
cursor = conn.cursor(dictionary=True)

entries = []
used_uids = set()


def build_uid(email):
    local_part, domain_part = email.split('@', 1)
    base_uid = local_part.replace('.', '_')
    candidate = base_uid
    if candidate in used_uids:
        domain_token = domain_part.split('.')[0].replace('.', '_')
        candidate = f'{base_uid}_{domain_token}'
    index = 2
    unique_candidate = candidate
    while unique_candidate in used_uids:
        unique_candidate = f'{candidate}{index}'
        index += 1
    used_uids.add(unique_candidate)
    return unique_candidate

try:
    cursor.execute("""
        SELECT nome_razao, email
        FROM Usuario_Colaborador
        WHERE status = 'Ativo'
        ORDER BY id_usuario
    """)
    for row in cursor.fetchall():
        username = build_uid(row['email'])
        entries.append({
            'dn': f'uid={username},{PEOPLE_DN}',
            'cn': row['nome_razao'],
            'sn': row['nome_razao'].split()[-1],
            'uid': username,
            'mail': row['email'],
            'password': DEFAULT_PASSWORD,
        })

    cursor.execute("""
        SELECT nome_razao, email
        FROM Usuario_Fornecedor
        WHERE status = 'Ativo'
        ORDER BY id_usuario
    """)
    for row in cursor.fetchall():
        username = build_uid(row['email'])
        entries.append({
            'dn': f'uid={username},{PEOPLE_DN}',
            'cn': row['nome_razao'],
            'sn': row['nome_razao'].split()[-1],
            'uid': username,
            'mail': row['email'],
            'password': DEFAULT_PASSWORD,
        })

    ldif_path = Path(__file__).resolve().parent / 'ldap' / 'bootstrap' / '60-sync-mysql.ldif'
    ldif_path.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.extend([
        f'dn: ou=People,{BASE_DN}',
        'objectClass: organizationalUnit',
        'ou: People',
        '',
    ])

    for entry in entries:
        lines.extend([
            f'dn: {entry["dn"]}',
            'objectClass: inetOrgPerson',
            'objectClass: top',
            f'cn: {entry["cn"]}',
            f'sn: {entry["sn"]}',
            f'uid: {entry["uid"]}',
            f'mail: {entry["mail"]}',
            f'userPassword: {entry["password"]}',
            ''
        ])

    ldif_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'LDIF gerado em: {ldif_path}')
    print(f'Total de entradas: {len(entries)}')
finally:
    cursor.close()
    conn.close()
