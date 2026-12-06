PORTNAME=	actual-server
DISTVERSION=	26.12.0
CATEGORIES=	www
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/
DISTFILES=	sync-server-${DISTVERSION}.tgz \
		actual-server-nodemodules-${DISTVERSION}.tar.xz
EXTRACT_ONLY=	sync-server-${DISTVERSION}.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Self-hosted personal finance sync server (Actual Budget)
WWW=		https://actualbudget.org/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24
USE_RC_SUBR=	actualserver

NO_BUILD=	yes
ONLY_FOR_ARCHS=	amd64
ONLY_FOR_ARCHS_REASON=	the bundled node_modules contain amd64 native addons

USERS=		actual
GROUPS=		actual

WRKSRC=		${WRKDIR}/package

ACTUAL_HOME=	${PREFIX}/share/actual-server
ACTUAL_DBDIR=	/var/db/actual
ACTUAL_LOGDIR=	/var/log/actual
ACTUAL_PORT=	5006

SUB_FILES=	pkg-message actual-server
SUB_LIST=	ACTUAL_HOME=${ACTUAL_HOME} \
		ACTUAL_DBDIR=${ACTUAL_DBDIR} \
		ACTUAL_LOGDIR=${ACTUAL_LOGDIR} \
		ACTUAL_PORT=${ACTUAL_PORT}

# The npm release tarball only carries the compiled server; its dependency
# tree (including the FreeBSD builds of better-sqlite3, bcrypt and argon2)
# is packaged separately and hosted next to it.
#
# To regenerate the node_modules tarball after a version bump:
#   npm install --omit=dev --dangerously-allow-all-scripts
#   tar -cJf actual-server-nodemodules-${DISTVERSION}.tar.xz \
#       --exclude 'node_modules/@actual-app/sync-server' \
#       --exclude 'node_modules/.bin/actual-server' node_modules

do-install:
	${MKDIR} ${STAGEDIR}${ACTUAL_HOME}
	${TAR} xf ${DISTDIR}/actual-server-nodemodules-${DISTVERSION}.tar.xz \
		-C ${STAGEDIR}${ACTUAL_HOME}
	cd ${WRKSRC} && ${COPYTREE_SHARE} . ${STAGEDIR}${ACTUAL_HOME}
	${MKDIR} ${STAGEDIR}${ACTUAL_DBDIR} ${STAGEDIR}${ACTUAL_LOGDIR}
	${INSTALL_SCRIPT} ${WRKDIR}/actual-server ${STAGEDIR}${PREFIX}/bin/actual-server

post-install:
	@${ECHO_CMD} "bin/actual-server" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${ACTUAL_HOME} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actual,actual,0750) ${ACTUAL_DBDIR}" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(actual,actual,0750) ${ACTUAL_LOGDIR}" >> ${TMPPLIST}

.include <bsd.port.mk>
