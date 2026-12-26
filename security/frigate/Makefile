PORTNAME=	frigate
DISTVERSION=	0.18.4
CATEGORIES=	security

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	NVR with realtime local object detection
WWW=		https://frigate.video/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE


USES=		localbase nodejs:24,build python:3.12 ssl
USE_GITHUB=	yes
GH_ACCOUNT=	blakeblackshear
GH_PROJECT=	frigate
GH_TAGNAME=	v${DISTVERSION}

USE_RC_SUBR=	frigate
USERS=		frigate
GROUPS=		frigate
PLIST=		${FILESDIR}/pkg-plist
PATCH_STRIP=	-p1

FRIGATE_WEBROOT=	${PREFIX}/share/frigate/web
GO2RTC_CONFIG=	${PREFIX}/etc/frigate/go2rtc.yml


# The web build needs node and npm.
BUILD_DEPENDS=	npm${NODEJS_SUFFIX}>0:www/npm${NODEJS_SUFFIX}
RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}aiofiles>0:devel/py-aiofiles@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}aiohttp>0:www/py-aiohttp@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}click>0:devel/py-click@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}cryptography>0:security/py-cryptography@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}fastapi>0:www/py-fastapi@${PY_FLAVOR} \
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
		${PYTHON_PKGNAMEPREFIX}pydantic2>0:devel/py-pydantic2@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}python-multipart>0:www/py-python-multipart@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pytz>0:devel/py-pytz@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}pyzmq>0:net/py-pyzmq@${PY_FLAVOR} \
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
		${PYTHON_PKGNAMEPREFIX}starlette>0:www/py-starlette@${PY_FLAVOR} \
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

SUB_FILES=	frigate pkg-message
SUB_LIST=	FRIGATE_WEBROOT=${FRIGATE_WEBROOT} \
		GO2RTC_CONFIG=${GO2RTC_CONFIG}

MAKE_ENV+=	HOME=${WRKDIR} \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_nodedir=${LOCALBASE} \
		npm_config_python=${PYTHON_CMD} \
		npm_config_jobs=${MAKE_JOBS_NUMBER} \
		npm_config_audit=false \
		npm_config_fund=false

do-build:
	# Web UI
	cd ${WRKSRC}/web && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm install --no-audit --no-fund \
		--dangerously-allow-all-scripts
	cd ${WRKSRC}/web && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm run build
	${MV} ${WRKSRC}/web/dist/BASE_PATH/monacoeditorwork/* ${WRKSRC}/web/dist/assets/
	${RM} -r ${WRKSRC}/web/dist/BASE_PATH
	@cd ${WRKSRC}/web && for f in $$(grep -rl '/BASE_PATH/' dist || true); do \
		${REINPLACE_CMD} 's|/BASE_PATH/|/|g' $$f; \
	done
	@${REINPLACE_CMD} 's|<body>|<body><script>window.baseUrl="/";</script>|' ${WRKSRC}/web/dist/index.html

do-install:
	# Python package
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC} && ${COPYTREE_SHARE} frigate ${STAGEDIR}${PYTHON_SITELIBDIR}
	${ECHO_CMD} 'VERSION = "${DISTVERSION}"' > ${STAGEDIR}${PYTHON_SITELIBDIR}/frigate/version.py
	# Migrations directory, frigate expects it in the install dir
	${MKDIR} ${STAGEDIR}/opt/frigate
	cd ${WRKSRC} && ${COPYTREE_SHARE} migrations ${STAGEDIR}/opt/frigate
	# Web UI
	${MKDIR} ${STAGEDIR}${FRIGATE_WEBROOT}
	cd ${WRKSRC}/web/dist && ${COPYTREE_SHARE} . ${STAGEDIR}${FRIGATE_WEBROOT}
	# go2rtc config generator
	${INSTALL_SCRIPT} ${FILESDIR}/frigate-go2rtc-config ${STAGEDIR}${LOCALBASE}/sbin/frigate-go2rtc-config
	# Sample config, labelmap and runtime directories
	${MKDIR} ${STAGEDIR}${PREFIX}/etc/frigate/models
	${INSTALL_DATA} ${FILESDIR}/config.yml.sample ${STAGEDIR}${PREFIX}/etc/frigate/config.yml.sample
	${INSTALL_DATA} ${FILESDIR}/labelmap.txt ${STAGEDIR}${PREFIX}/etc/frigate/labelmap.txt
	${MKDIR} ${STAGEDIR}/media/frigate/clips ${STAGEDIR}/media/frigate/recordings
	${MKDIR} ${STAGEDIR}/tmp/cache

post-install:
	@cd ${STAGEDIR} && ${FIND} opt/frigate -mindepth 1 -type d | ${SORT} -r | \
		${SED} -e 's#^#@dir /#' >> ${TMPPLIST}
	@cd ${STAGEDIR} && ${FIND} opt/frigate -not -type d | ${SORT} | \
		${SED} -e 's#^#/#' >> ${TMPPLIST}
	@cd ${STAGEDIR}${PREFIX} && ${FIND} lib/python${PYTHON_VER}/site-packages/frigate -type d | \
		${SORT} -r | ${SED} -e 's#^#@dir #' >> ${TMPPLIST}
	@cd ${STAGEDIR}${PREFIX} && ${FIND} lib/python${PYTHON_VER}/site-packages/frigate -not -type d | \
		${SORT} >> ${TMPPLIST}
	@cd ${STAGEDIR}${PREFIX} && ${FIND} share/frigate/web -type d | \
		${SORT} -r | ${SED} -e 's#^#@dir #' >> ${TMPPLIST}
	@cd ${STAGEDIR}${PREFIX} && ${FIND} share/frigate/web -not -type d | \
		${SORT} >> ${TMPPLIST}

.include <bsd.port.mk>
