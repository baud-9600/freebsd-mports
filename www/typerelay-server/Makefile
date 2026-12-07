PORTNAME=	typerelay-server
PORTVERSION=	0.6.0
PORTREVISION=	16
CATEGORIES=	www

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	TypeRelay server component (Node.js)
WWW=		https://typerelay.com

MASTER_SITES=	https://github.com/typerelay/typerelay/archive/refs/heads/ \
		https://pkg.asdfghasdfgh.de/packages/
DISTFILES=	develop.tar.gz \
		typerelay-template.wasm
EXTRACT_ONLY=	develop.tar.gz
DISTNAME=	typerelay-develop

LICENSE=	AGPLv3
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24

BUILD_DEPENDS=	npm${NODEJS_SUFFIX}>0:www/npm${NODEJS_SUFFIX}
RUN_DEPENDS=	node:www/node24

OPTIONS_DEFINE=	MONGODB
MONGODB_DESC=	Install databases/mongodb80 (off if you already run MongoDB)
MONGODB_RUN_DEPENDS=	mongodb80>0:databases/mongodb80

USE_RC_SUBR=	typerelay-server

USERS=		www
GROUPS=		www


PNPM_VERSION=	12.23.0

MAKE_ENV+=	HOME=${WRKDIR}/home \
		PNPM_HOME=${WRKDIR}/home \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_audit=false \
		npm_config_fund=false

do-build:
	${SETENV} ${MAKE_ENV} ${LOCALBASE}/bin/npm install -g \
		pnpm@${PNPM_VERSION} --prefix ${WRKDIR}/pnpm --no-audit --no-fund
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		PATH=${WRKDIR}/pnpm/bin:$${PATH} \
		pnpm --filter @typerelay/server install --frozen-lockfile
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		PATH=${WRKDIR}/pnpm/bin:$${PATH} \
		pnpm --filter @typerelay/server deploy --prod ${WRKDIR}/deploy

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/typerelay-server/apps/server
	cd ${WRKDIR}/deploy && ${COPYTREE_SHARE} . \
		${STAGEDIR}${PREFIX}/typerelay-server/apps/server
	${MKDIR} ${STAGEDIR}${PREFIX}/share/typerelay
	${INSTALL_DATA} ${DISTDIR}/typerelay-template.wasm \
		${STAGEDIR}${PREFIX}/share/typerelay/template.wasm
	${MKDIR} ${STAGEDIR}${ETCDIR}
	${INSTALL_DATA} ${FILESDIR}/config.env.sample \
		${STAGEDIR}${ETCDIR}/typerelay-server.env.sample

post-install:
	@${ECHO_CMD} "share/typerelay/template.wasm" >> ${TMPPLIST}
	@${ECHO_CMD} "@sample etc/typerelay-server.env.sample" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${PREFIX}/typerelay-server -not -type d | \
		${SORT} | ${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
