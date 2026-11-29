# Flat release image: one layer holding the stacked image's merged filesystem; config restated exactly.
FROM nexum-stacked:v16-prod-231-rc3 AS stacked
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
LABEL "com.nexumair.base.digest"="sha256:73e358c303b228451787785beab5d73b97940e6d936621e2718ba8ee5ee57be8"
LABEL "com.nexumair.branding.commit"="5506837a84f504bdf1d5bdce582d0f9cc1a64e99"
LABEL "com.nexumair.dependency.release"="v16-prod-226-rc3"
LABEL "com.nexumair.eam.commit"="63c51e3bc1cded08b4c403f5b20a43c6bf3d88e5"
LABEL "com.nexumair.eam_sha"="63c51e3"
LABEL "com.nexumair.erpnext.version"="16.60.0"
LABEL "com.nexumair.framework.release"="v16-prod-231"
LABEL "com.nexumair.frappe.version"="16.60.2"
LABEL "com.nexumair.my_branding.commit"="5506837a84f504bdf1d5bdce582d0f9cc1a64e99"
LABEL "com.nexumair.my_branding.source"="v16-prod-231"
LABEL "com.nexumair.my_branding_sha"="5506837"
LABEL "com.nexumair.release"="v16-prod-231"
LABEL "com.nexumair.security.hrms_ghsa_jfmr"="upstream"
VOLUME ["/home/frappe/frappe-bench/logs", "/home/frappe/frappe-bench/sites"]
WORKDIR /home/frappe/frappe-bench
USER frappe
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["start.sh"]
