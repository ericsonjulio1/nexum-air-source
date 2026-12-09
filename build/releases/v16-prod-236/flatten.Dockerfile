# Flat release image: one layer holding the stacked image's merged filesystem; config restated exactly.
FROM nexum-stacked:v16-prod-236-rc1 AS stacked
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
LABEL "com.nexumair.base.digest"="sha256:e60002cf6793b6113ab51349a10ec57b7680cffa46eb447febe1c73774ca309d"
LABEL "com.nexumair.branding.commit"="9790913b0fe8aa87b9c10e3916277b6ed31ddd55"
LABEL "com.nexumair.dependency.release"="v16-prod-226-rc3"
LABEL "com.nexumair.eam.commit"="df2478c88b79d2e96be355e4e6cd6ce2694d0d0e"
LABEL "com.nexumair.eam_sha"="df2478c"
LABEL "com.nexumair.erpnext.version"="16.62.0"
LABEL "com.nexumair.framework.release"="v16-prod-236"
LABEL "com.nexumair.frappe.version"="16.63.2"
LABEL "com.nexumair.my_branding.commit"="9790913b0fe8aa87b9c10e3916277b6ed31ddd55"
LABEL "com.nexumair.my_branding.source"="v16-prod-236"
LABEL "com.nexumair.my_branding_sha"="9790913"
LABEL "com.nexumair.release"="v16-prod-236"
LABEL "com.nexumair.security.hrms_ghsa_jfmr"="upstream"
VOLUME ["/home/frappe/frappe-bench/logs", "/home/frappe/frappe-bench/sites"]
WORKDIR /home/frappe/frappe-bench
USER frappe
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["start.sh"]
