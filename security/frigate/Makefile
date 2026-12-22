PORTNAME=	frigate
DISTVERSION=	0.18.4
CATEGORIES=	security
MASTER_SITES=	https://codeload.github.com/blakeblackshear/frigate/tar.gz/v${DISTVERSION} | \
		https://nginx.org/download/ | \
		https://codeload.github.com/dio-az/nginx-vod-module/tar.gz/v1.11.3 | \
		https://codeload.github.com/vision5/ngx_devel_kit/tar.gz/v0.3.3 | \
		https://codeload.github.com/openresty/set-misc-nginx-module/tar.gz/v0.33

NGINX_VERSION=	1.30.7
NGINX_VOD_MODULE_VERSION=	1.11.3
NGX_DEVEL_KIT_VERSION=	0.3.3
SET_MISC_MODULE_VERSION=	0.33

DISTFILES=	${DISTNAME}${EXTRACT_SUFX} \
		nginx-${NGINX_VERSION}.tar.gz \
		nginx-vod-module-${NGINX_VOD_MODULE_VERSION}.tar.gz \
		ngx_devel_kit-${NGX_DEVEL_KIT_VERSION}.tar.gz \
		set-misc-nginx-module-${SET_MISC_MODULE_VERSION}.tar.gz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	NVR with realtime local object detection
WWW=		https://frigate.video/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24 python:3.12
USE_RC_SUBR=	frigate
USERS=		frigate
GROUPS=		frigate

FRIGATE_WEBROOT=	${PREFIX}/share/frigate/web
FRIGATE_NGINXCONF=	${PREFIX}/etc/frigate/nginx/nginx.conf
FRIGATE_NGINXDIR=	${PREFIX}/etc/frigate/nginx
FRIGATE_NGINXBIN=	${PREFIX}/frigate/nginx/sbin/nginx
GO2RTC_CONFIG=	/config/go2rtc.yml

# The web build needs node and npm; nginx is built with the kaltura VOD
# module, which the stock nginx port does not provide.
BUILD_DEPENDS=	pcre2>0:devel/pcre2 \
		openssl>0:security/openssl \
		${NODEJS_PKGNAMEPREFIX}npm>0:www/npm${NODEJS_SUFFIX}

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}aiofiles>0:devel/py-aiofiles@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}cryptography>0:security/py-cryptography@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}filelock>0:sysutils/py-filelock@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}google-genai>0:misc/py-google-genai@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}httpx>0:www/py-httpx@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}joserfc>0:security/py-joserfc@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}markupsafe>0:textproc/py-markupsafe@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}norfair>0:devel/py-norfair@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}numpy>0:math/py-numpy@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}ollama>0:misc/py-ollama@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}onnxruntime>0:misc/py-onnxruntime@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}onvif-zeep>0:net/py-onvif-zeep@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}openai>0:misc/py-openai@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}opencv-python-headless>0:graphics/py-opencv-python-headless@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}paho-mqtt>0:net/py-paho-mqtt@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pandas>0:math/py-pandas@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pathvalidate>0:devel/py-pathvalidate@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}peewee>=3,<4:databases/py-peewee@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}peewee-migrate>0:databases/py-peewee-migrate@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pillow>0:graphics/py-pillow@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}prometheus-client>0:net-mgmt/py-prometheus-client@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}psutil>0:sysutils/py-psutil@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}py3nvml>0:devel/py-py3nvml@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pyclipper>0:math/py-pyclipper@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pydantic>0:devel/py-pydantic@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pytz>0:devel/py-pytz@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}rapidfuzz>0:devel/py-rapidfuzz@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}regex>0:textproc/py-regex@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}requests>0:www/py-requests@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}rich>0:textproc/py-rich@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}ruamel.yaml>0:devel/py-ruamel.yaml@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}scikit-image>0:graphics/py-scikit-image@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}scipy>0:science/py-scipy@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}shapely>0:devel/py-shapely@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}setproctitle>0:devel/py-setproctitle@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}slowapi>0:www/py-slowapi@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}starlette-context>0:www/py-starlette-context@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}titlecase>0:textproc/py-titlecase@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}transformers>0:misc/py-transformers@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}tzlocal>0:devel/py-tzlocal@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}unidecode>0:converters/py-unidecode@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}uvicorn>0:www/py-uvicorn@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}vapid>0:security/py-vapid@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}webpush>0:security/py-webpush@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}ws4py>0:devel/py-ws4py@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}zeep>0:net/py-zeep@${PY_FLAVOR} \
		${LOCALBASE}/bin/ffmpeg:multimedia/ffmpeg \
		${LOCALBASE}/bin/go2rtc:multimedia/go2rtc

SUB_FILES=	frigate nginx.conf nginx-auth_location.conf pkg-message
SUB_LIST=	FRIGATE_WEBROOT=${FRIGATE_WEBROOT} \
		FRIGATE_NGINXCONF=${FRIGATE_NGINXCONF} \
		FRIGATE_NGINXDIR=${FRIGATE_NGINXDIR} \
		FRIGATE_NGINXBIN=${FRIGATE_NGINXBIN} \
		GO2RTC_CONFIG=${GO2RTC_CONFIG}

MAKE_ENV+=	HOME=${WRKDIR} \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_python=${PYTHON_CMD} \
		npm_config_jobs=${MAKE_JOBS_NUMBER} \
		npm_config_audit=false \
		npm_config_fund=false

do-build:
	# Web UI
	cd ${WRKSRC}/web && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm ci --no-audit --no-fund --dangerously-allow-all-scripts
	cd ${WRKSRC}/web && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm run build
	${MV} ${WRKSRC}/web/dist/BASE_PATH/monacoeditorwork/* ${WRKSRC}/web/dist/assets/
	${RM} -r ${WRKSRC}/web/dist/BASE_PATH
	# nginx with the kaltura VOD module for recording playback
	cd ${WRKDIR}/nginx-${NGINX_VERSION} && ./configure \
		--prefix=${WRKDIR}/nginx-prefix \
		--with-file-aio \
		--with-http_sub_module \
		--with-http_ssl_module \
		--with-http_v2_module \
		--with-http_auth_request_module \
		--with-http_realip_module \
		--with-threads \
		--add-module=${WRKDIR}/ngx_devel_kit-${NGX_DEVEL_KIT_VERSION} \
		--add-module=${WRKDIR}/set-misc-nginx-module-${SET_MISC_MODULE_VERSION} \
		--add-module=${WRKDIR}/nginx-vod-module-${NGINX_VOD_MODULE_VERSION} \
		--with-cc-opt="-O3 -Wno-error=implicit-fallthrough"
	cd ${WRKDIR}/nginx-${NGINX_VERSION} && ${MAKE_PROGRAM}

do-install:
	# Python package
	${MKDIR} ${STAGEDIR}${LOCALBASE}/lib/python${PYTHON_VER}/site-packages
	cd ${WRKSRC} && ${COPYTREE_SCRIPT} frigate \
		${STAGEDIR}${LOCALBASE}/lib/python${PYTHON_VER}/site-packages/frigate
	# Migrations directory, frigate expects it in the install dir
	${MKDIR} ${STAGEDIR}/opt/frigate
	cd ${WRKSRC} && ${COPYTREE_DATA} migrations ${STAGEDIR}/opt/frigate/migrations
	# Web UI
	cd ${WRKSRC}/web && ${COPYTREE_DATA} dist ${STAGEDIR}${FRIGATE_WEBROOT}
	# nginx
	${MKDIR} ${STAGEDIR}${FRIGATE_NGINXBIN:H}
	${INSTALL_PROGRAM} ${WRKDIR}/nginx-${NGINX_VERSION}/objs/nginx ${STAGEDIR}${FRIGATE_NGINXBIN}
	${MKDIR} ${STAGEDIR}${FRIGATE_NGINXDIR}
	${INSTALL_DATA} ${WRKDIR}/nginx-${NGINX_VERSION}/conf/mime.types ${STAGEDIR}${FRIGATE_NGINXDIR}/mime.types
	${INSTALL_DATA} ${FILESDIR}/nginx.conf ${STAGEDIR}${FRIGATE_NGINXCONF}
	${INSTALL_DATA} ${FILESDIR}/nginx-auth_request.conf ${STAGEDIR}${FRIGATE_NGINXDIR}/auth_request.conf
	${INSTALL_DATA} ${FILESDIR}/nginx-auth_location.conf ${STAGEDIR}${FRIGATE_NGINXDIR}/auth_location.conf
	${INSTALL_DATA} ${FILESDIR}/nginx-proxy.conf ${STAGEDIR}${FRIGATE_NGINXDIR}/proxy.conf
	${INSTALL_DATA} ${FILESDIR}/nginx-proxy_trusted_headers.conf ${STAGEDIR}${FRIGATE_NGINXDIR}/proxy_trusted_headers.conf
	# go2rtc config generator
	${INSTALL_SCRIPT} ${FILESDIR}/frigate-go2rtc-config ${STAGEDIR}${LOCALBASE}/sbin/frigate-go2rtc-config
	# Sample config
	${MKDIR} ${STAGEDIR}/config
	${INSTALL_DATA} ${FILESDIR}/config.yml.sample ${STAGEDIR}/config/config.yml.sample
	${STRIP_CMD} ${STAGEDIR}${FRIGATE_NGINXBIN}

post-install:
	${FIND} ${STAGEDIR}/opt ${STAGEDIR}${FRIGATE_WEBROOT} \
		${STAGEDIR}${LOCALBASE}/lib/python${PYTHON_VER}/site-packages/frigate \
		-not -type d | ${SORT} | ${SED} -e 's#^${STAGEDIR}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
