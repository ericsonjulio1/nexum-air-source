# Flat release image: one layer holding the stacked image's merged filesystem; config restated exactly.
FROM nexum-stacked:v16-prod-237-rc1 AS stacked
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
LABEL "com.nexumair.base.digest"="sha256:dd311c07f69f90fe4d6713358fa8287c63e7b1c89f4d87fd3ceab4e71ee998d6"
LABEL "com.nexumair.branding.commit"="6bfe56590d4098a3c0e2b5a8ac4737ffd858f306"
LABEL "com.nexumair.dependency.release"="v16-prod-226-rc3"
LABEL "com.nexumair.eam.commit"="e69e037f0b3e02978f01180fa1f67c01041f6267"
LABEL "com.nexumair.eam_sha"="e69e037"
LABEL "com.nexumair.erpnext.version"="16.63.0"
LABEL "com.nexumair.framework.release"="v16-prod-237"
LABEL "com.nexumair.frappe.version"="16.65.0"
LABEL "com.nexumair.my_branding.commit"="6bfe56590d4098a3c0e2b5a8ac4737ffd858f306"
LABEL "com.nexumair.my_branding.source"="v16-prod-237"
LABEL "com.nexumair.my_branding_sha"="6bfe565"
LABEL "com.nexumair.release"="v16-prod-237"
LABEL "com.nexumair.security.hrms_ghsa_jfmr"="upstream"
VOLUME ["/home/frappe/frappe-bench/logs", "/home/frappe/frappe-bench/sites"]
WORKDIR /home/frappe/frappe-bench
USER frappe
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["start.sh"]
