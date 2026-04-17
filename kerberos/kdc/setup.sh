#!/bin/bash
set -e

REALM=${KRB5_REALM:-SUAEMPRESA.LOCAL}
MASTER_PASSWORD=${KRB5_MASTER_PASSWORD:-change_me_krb5_master_password}
ADMIN_PASSWORD=${KRB5_ADMIN_PASSWORD:-change_me_krb5_admin_password}
USER_ADMIN_PASSWORD=${KRB5_USER_ADMIN_PASSWORD:-change_me_krb5_user_admin_password}
USER_AUDITOR_PASSWORD=${KRB5_USER_AUDITOR_PASSWORD:-change_me_krb5_user_auditor_password}
USER_GESTOR_PASSWORD=${KRB5_USER_GESTOR_PASSWORD:-change_me_krb5_user_gestor_password}

if [ ! -f /var/lib/krb5kdc/principal ]; then
  echo "Initializing Kerberos database for realm ${REALM}"
  kdb5_util create -s -r "${REALM}" -P "${MASTER_PASSWORD}"

  kadmin.local -q "addprinc -pw ${ADMIN_PASSWORD} admin/admin@${REALM}"
  kadmin.local -q "addprinc -pw ${USER_ADMIN_PASSWORD} admin.edenred@${REALM}"
  kadmin.local -q "addprinc -pw ${USER_AUDITOR_PASSWORD} auditor.edenred@${REALM}"
  kadmin.local -q "addprinc -pw ${USER_GESTOR_PASSWORD} gestor.edenred@${REALM}"
fi

if [ ! -f /etc/krb5kdc/kadm5.keytab ] || [ ! -f /var/lib/krb5kdc/principal ]; then
  kadmin.local -q "getprinc krbtgt/${REALM}@${REALM}" >/dev/null 2>&1 || true
fi

krb5kdc -n &
exec kadmind -nofork
