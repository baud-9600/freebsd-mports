PORTNAME=	actualbudget-mk
DISTVERSION=	26.12.0
PORTREVISION=	2
CATEGORIES=	www
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/
DISTNAME=	sync-server-${DISTVERSION}-mk
EXTRACT_SUFX=	.tgz
DISTFILES=	${DISTNAME}${EXTRACT_SUFX} npm-cache-${DISTVERSION}.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Self-hosted personal finance sync server (FinTS fork)
WWW=		https://actualbudget.org/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

CONFLICTS=	actualbudget-[0-9]*

# better-sqlite3 and bcrypt have no FreeBSD prebuild and compile with node-gyp.
USES=		compiler:c++17-lang nodejs:24 python:build
NEED_ROOT=	yes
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
		npm_config_cache=${WRKDIR}/npmcache \
		npm_config_nodedir=${PREFIX} \
		npm_config_python=${PYTHON_CMD} \
		npm_config_jobs=${MAKE_JOBS_NUMBER} \
		npm_config_audit=false \
		npm_config_fund=false

# lib-fints is installed into its own prefix so npm cannot re-resolve the
# runtime tree that the lockfile pins; only its own packages are merged in.
do-build:
	${CP} ${FILESDIR}/package-lock.json ${WRKSRC}/
	# The npm cache is a distfile so the build does not depend on the registry;
	# it carries every tarball the lockfile and lib-fints need.
	${TAR} -xzf ${DISTDIR}/npm-cache-${DISTVERSION}.tgz -C ${WRKDIR}
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm ci --offline --omit=dev --no-audit --no-fund \
		--dangerously-allow-all-scripts
	${MKDIR} ${WRKDIR}/fints
	cd ${WRKDIR}/fints && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm install --offline --omit=dev --no-package-lock \
		--no-audit --no-fund --ignore-scripts lib-fints@1.6.0
	${CP} -R ${WRKDIR}/fints/node_modules/. ${WRKSRC}/node_modules/
	${RM} -rf ${WRKSRC}/node_modules/@actual-app/web/build
	${CP} -R ${WRKSRC}/web-build ${WRKSRC}/node_modules/@actual-app/web/build
	${RM} -rf ${WRKSRC}/web-build

do-install:
	${MKDIR} ${STAGEDIR}${ACTUAL_HOME}
	cd ${WRKSRC} && ${COPYTREE_SHARE} . ${STAGEDIR}${ACTUAL_HOME}
	# The distfile is assembled on a foreign host, so normalize the owner
	# before pkg records it in the manifest.
	${CHOWN} -R root:wheel ${STAGEDIR}${ACTUAL_HOME}
	${MKDIR} ${STAGEDIR}${ACTUAL_DBDIR} ${STAGEDIR}${ACTUAL_LOGDIR}
	${INSTALL_SCRIPT} ${WRKDIR}/actualbudget-cli ${STAGEDIR}${PREFIX}/bin/actualbudget

post-install:
	@${ECHO_CMD} "bin/actualbudget" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${ACTUAL_HOME} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actualbudget,actualbudget,0750) ${ACTUAL_DBDIR}" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actualbudget,actualbudget,0750) ${ACTUAL_LOGDIR}" >> ${TMPPLIST}

.include <bsd.port.mk>
