PORTNAME=	actualbudget
DISTVERSION=	26.12.0
CATEGORIES=	www
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/
DISTNAME=	sync-server-${DISTVERSION}
EXTRACT_SUFX=	.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Self-hosted personal finance sync server (Actual Budget)
WWW=		https://actualbudget.org/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

# better-sqlite3 and bcrypt have no FreeBSD prebuild and compile with node-gyp.
USES=		compiler:c++17-lang nodejs:24 python:build
USE_RC_SUBR=	actualbudget

BUILD_DEPENDS=	gmake:devel/gmake \
		npm${NODEJS_SUFFIX}>0:www/npm${NODEJS_SUFFIX}

USERS=		actualbudget
GROUPS=		actualbudget

WRKSRC=		${WRKDIR}/package

ACTUAL_HOME=	${PREFIX}/share/actualbudget
ACTUAL_DBDIR=	/var/db/actualbudget
ACTUAL_LOGDIR=	/var/log/actualbudget
ACTUAL_PORT=	5006

SUB_FILES=	pkg-message actualbudget-cli
SUB_LIST=	ACTUAL_HOME=${ACTUAL_HOME} \
		ACTUAL_DBDIR=${ACTUAL_DBDIR} \
		ACTUAL_LOGDIR=${ACTUAL_LOGDIR} \
		ACTUAL_PORT=${ACTUAL_PORT}

MAKE_ENV+=	HOME=${WRKDIR} \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_nodedir=${PREFIX} \
		npm_config_python=${PYTHON_CMD} \
		npm_config_jobs=${MAKE_JOBS_NUMBER} \
		npm_config_audit=false \
		npm_config_fund=false

do-build:
	${CP} ${FILESDIR}/package-lock.json ${WRKSRC}/
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm ci --omit=dev --no-audit --no-fund \
		--dangerously-allow-all-scripts

do-install:
	${MKDIR} ${STAGEDIR}${ACTUAL_HOME}
	cd ${WRKSRC} && ${COPYTREE_SHARE} . ${STAGEDIR}${ACTUAL_HOME}
	${MKDIR} ${STAGEDIR}${ACTUAL_DBDIR} ${STAGEDIR}${ACTUAL_LOGDIR}
	${INSTALL_SCRIPT} ${WRKDIR}/actualbudget-cli ${STAGEDIR}${PREFIX}/bin/actualbudget

post-install:
	@${ECHO_CMD} "bin/actualbudget" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${ACTUAL_HOME} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actualbudget,actualbudget,0750) ${ACTUAL_DBDIR}" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actualbudget,actualbudget,0750) ${ACTUAL_LOGDIR}" >> ${TMPPLIST}

.include <bsd.port.mk>
