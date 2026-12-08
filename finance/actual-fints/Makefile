PORTNAME=	actual-fints
DISTVERSION=	0.1.0
CATEGORIES=	finance
MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Import FinTS (HBCI) transactions into Actual Budget
WWW=		https://github.com/baud-9600/freebsd-mports

LICENSE=	MIT
LICENSE_FILE=	${FILESDIR}/LICENSE

# The sources live in files/ because this is an overlay-only tool: no
# distfile, no upstream release to fetch. better-sqlite3 (pulled in by
# @actual-app/api) has no FreeBSD prebuild and compiles with node-gyp during
# npm ci, hence the compiler and python build dependencies.
USES=		nodejs:24 compiler:c++17-lang python:build
BUILD_DEPENDS=	gmake:devel/gmake \
		npm${NODEJS_SUFFIX}>0:www/npm${NODEJS_SUFFIX}
RUN_DEPENDS=	actualbudget>0:www/actualbudget

NO_ARCH=	yes
NO_WRKSUBDIR=	yes
WRKSRC=		${WRKDIR}/actual-fints

SUB_FILES=	actual-fints actual-fints.periodic pkg-message
SUB_LIST=	ACTUAL_FINTS_DATADIR=${PREFIX}/share/actual-fints

MAKE_ENV+=	HOME=${WRKDIR} \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_nodedir=${PREFIX} \
		npm_config_python=${PYTHON_CMD} \
		npm_config_jobs=${MAKE_JOBS_NUMBER} \
		npm_config_audit=false \
		npm_config_fund=false

do-build:
	${MKDIR} ${WRKSRC}
	cd ${FILESDIR} && ${COPYTREE_SHARE} "package.json package-lock.json src test" ${WRKSRC}/
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm ci --omit=dev --no-audit --no-fund \
		--dangerously-allow-all-scripts
	cd ${WRKSRC} && ${LOCALBASE}/bin/node --test test/*.test.js

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/share/actual-fints
	cd ${WRKSRC} && ${COPYTREE_SHARE} . ${STAGEDIR}${PREFIX}/share/actual-fints
	${INSTALL_SCRIPT} ${WRKDIR}/actual-fints ${STAGEDIR}${PREFIX}/bin/actual-fints
	${MKDIR} ${STAGEDIR}${PREFIX}/etc/periodic/daily
	${INSTALL_SCRIPT} ${WRKDIR}/actual-fints.periodic \
		${STAGEDIR}${PREFIX}/etc/periodic/daily/actual-fints
	${INSTALL_DATA} ${FILESDIR}/actual-fints.json.sample \
		${STAGEDIR}${PREFIX}/etc/actual-fints.json.sample
	${MKDIR} ${STAGEDIR}/var/db/actual-fints

post-install:
	@${ECHO_CMD} "bin/actual-fints" >> ${TMPPLIST}
	@${ECHO_CMD} "etc/periodic/daily/actual-fints" >> ${TMPPLIST}
	@${ECHO_CMD} "@sample etc/actual-fints.json.sample" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir /var/db/actual-fints" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${PREFIX}/share/actual-fints -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
