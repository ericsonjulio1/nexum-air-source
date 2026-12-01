# Flat release image: one layer holding the stacked image's merged filesystem; config restated exactly.
FROM nexum-stacked:v16-prod-232-rc12 AS stacked
FROM scratch
COPY --from=stacked / /
ENV PATH="/home/frappe/.nvm/versions/node/v24.12.0/bin/:/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ENV PYTHON_VERSION="3.14.2"
ENV PYTHON_SHA256="ce543ab854bc256b61b71e9b27f831ffd1bfd60a479d639f8be7f9757cf573e9"
ENV NVM_DIR="/home/frappe/.nvm"
ENV NODE_OPTIONS="--max-old-space-size=2560 --use-openssl-ca"
ENV COREPACK_ENABLE_DOWNLOAD_PROMPT="0"
ENV ORT_DISABLE_TELEMETRY="1"
ENV LITELLM_LOCAL_MODEL_COST_MAP="True"
LABEL "com.nexumair.base.digest"="sha256:8d6d22d5857dc10abbf32353c4b095b922e6b2b299896088b7924a7391c7ee04"
LABEL "com.nexumair.branding.commit"="3e2e5fbfb90f1d5ae13386f19ddbcde0f933e229"
LABEL "com.nexumair.dependency.release"="v16-prod-226-rc3"
LABEL "com.nexumair.eam.commit"="979506ab0494ccdb51b8a9e715ae82db10a15160"
LABEL "com.nexumair.eam_sha"="979506a"
LABEL "com.nexumair.erpnext.version"="16.61.0"
LABEL "com.nexumair.framework.release"="v16-prod-232"
LABEL "com.nexumair.frappe.version"="16.61.0"
LABEL "com.nexumair.my_branding.commit"="3e2e5fbfb90f1d5ae13386f19ddbcde0f933e229"
LABEL "com.nexumair.my_branding.source"="v16-prod-232"
LABEL "com.nexumair.my_branding_sha"="3e2e5fb"
LABEL "com.nexumair.release"="v16-prod-232"
LABEL "com.nexumair.security.hrms_ghsa_jfmr"="upstream"
VOLUME ["/home/frappe/frappe-bench/logs", "/home/frappe/frappe-bench/sites"]
WORKDIR /home/frappe/frappe-bench
USER frappe
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["start.sh"]
