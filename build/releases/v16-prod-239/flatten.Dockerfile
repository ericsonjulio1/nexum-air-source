# Flat release image: one layer holding the stacked image's merged filesystem; config restated exactly.
FROM nexum-stacked:v16-prod-239-rc1 AS stacked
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
LABEL "com.nexumair.base.digest"="sha256:43159c2ef5c9482a4f56a1b86e443f620d48a5385d5a6a3b1147aeb2bde9a269"
LABEL "com.nexumair.branding.commit"="314d6be42512daf53cc7c813149d617807de0cc6"
LABEL "com.nexumair.dependency.release"="v16-prod-226-rc3"
LABEL "com.nexumair.eam.commit"="fcbed190c1a4ef00ef67922a3dcb48a447203dda"
LABEL "com.nexumair.eam_sha"="fcbed19"
LABEL "com.nexumair.erpnext.version"="16.64.1"
LABEL "com.nexumair.framework.release"="v16-prod-239"
LABEL "com.nexumair.frappe.version"="16.68.0"
LABEL "com.nexumair.my_branding.commit"="314d6be42512daf53cc7c813149d617807de0cc6"
LABEL "com.nexumair.my_branding.source"="v16-prod-239"
LABEL "com.nexumair.my_branding_sha"="314d6be"
LABEL "com.nexumair.release"="v16-prod-239"
LABEL "com.nexumair.security.hrms_ghsa_jfmr"="upstream"
VOLUME ["/home/frappe/frappe-bench/logs", "/home/frappe/frappe-bench/sites"]
WORKDIR /home/frappe/frappe-bench
USER frappe
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["start.sh"]
