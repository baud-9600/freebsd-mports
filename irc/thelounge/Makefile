PORTNAME=	thelounge
DISTVERSION=	4.5.2
CATEGORIES=	irc
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/
DISTFILES=	thelounge-${DISTVERSION}.tgz \
		thelounge-nodemodules-${DISTVERSION}.tar.xz
EXTRACT_ONLY=	thelounge-${DISTVERSION}.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Self-hosted web IRC client
WWW=		https://thelounge.chat/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24
USE_RC_SUBR=	thelounge

NO_BUILD=	yes
NO_ARCH=	yes

USERS=		thelounge
GROUPS=		thelounge

WRKSRC=		${WRKDIR}/package

THELOUNGE_ROOT=	${PREFIX}/share/thelounge
THELOUNGE_DBDIR=/var/db/thelounge
THELOUNGE_LOGDIR=/var/log/thelounge

SUB_FILES=	pkg-message thelounge-cli
SUB_LIST=	THELOUNGE_ROOT=${THELOUNGE_ROOT} \
		THELOUNGE_DBDIR=${THELOUNGE_DBDIR} \
		THELOUNGE_LOGDIR=${THELOUNGE_LOGDIR}

# The npm release tarball carries the compiled server and web client; the
# dependency tree is packaged separately so that the build needs no network.
#
# To regenerate the node_modules tarball after a version bump:
#   npm install --omit=dev --allow-git=all --dangerously-allow-all-scripts
#   tar -cJf thelounge-nodemodules-${DISTVERSION}.tar.xz node_modules

do-install:
	${MKDIR} ${STAGEDIR}${THELOUNGE_ROOT}
	${TAR} xf ${DISTDIR}/thelounge-nodemodules-${DISTVERSION}.tar.xz \
		-C ${STAGEDIR}${THELOUNGE_ROOT}
	cd ${WRKSRC} && ${COPYTREE_SHARE} . ${STAGEDIR}${THELOUNGE_ROOT}
	${MKDIR} ${STAGEDIR}${THELOUNGE_DBDIR} ${STAGEDIR}${THELOUNGE_LOGDIR}
	${INSTALL_SCRIPT} ${WRKDIR}/thelounge-cli ${STAGEDIR}${PREFIX}/bin/thelounge

post-install:
	@${ECHO_CMD} "bin/thelounge" >> ${TMPPLIST}
	${FIND} -s ${STAGEDIR}${THELOUNGE_ROOT} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(thelounge,thelounge,0750) ${THELOUNGE_DBDIR}" >> ${TMPPLIST}
	@${ECHO_CMD} "@dir(thelounge,thelounge,0750) ${THELOUNGE_LOGDIR}" >> ${TMPPLIST}

.include <bsd.port.mk>
