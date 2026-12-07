PORTNAME=	thelounge
DISTVERSION=	4.5.2
CATEGORIES=	irc
MASTER_SITES=	https://pkg.asdfghasdfgh.de/packages/
DISTFILES=	thelounge-${DISTVERSION}.tgz
EXTRACT_ONLY=	thelounge-${DISTVERSION}.tgz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Self-hosted web IRC client
WWW=		https://thelounge.chat/

LICENSE=	MIT
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24
USE_RC_SUBR=	thelounge

BUILD_DEPENDS=	git:devel/git \
		npm${NODEJS_SUFFIX}>0:www/npm${NODEJS_SUFFIX}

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

MAKE_ENV+=	HOME=${WRKDIR} \
		npm_config_cache=${WRKDIR}/.npm \
		npm_config_audit=false \
		npm_config_fund=false

# irc-framework is a git dependency upstream; npm(1) refuses git sources
# unless explicitly allowed.
do-build:
	${CP} ${FILESDIR}/package-lock.json ${WRKSRC}/
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} \
		${LOCALBASE}/bin/npm ci --omit=dev --no-audit --no-fund \
		--allow-git=all --dangerously-allow-all-scripts

do-install:
	${MKDIR} ${STAGEDIR}${THELOUNGE_ROOT}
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
