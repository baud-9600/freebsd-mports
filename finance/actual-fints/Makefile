PORTNAME=	actual-fints
DISTVERSION=	0.1.0
CATEGORIES=	finance
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/distfiles/
DISTNAME=	${PORTNAME}-${DISTVERSION}
EXTRACT_SUFX=	.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Import FinTS (HBCI) transactions into Actual Budget
WWW=		https://github.com/baud-9600/freebsd-mports

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

# node_modules ships inside the distfile: the build jails have no network, so
# npm ci cannot run here. files/make-distfile.sh regenerates the tarball.
USES=		nodejs:24

NO_ARCH=	yes

SUB_FILES=	actual-fints actual-fints.periodic pkg-message
SUB_LIST=	ACTUAL_FINTS_DATADIR=${PREFIX}/share/actual-fints

do-build:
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
