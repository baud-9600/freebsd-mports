PORTNAME=	typerelay-server
PORTVERSION=	0.6.0
PORTREVISION=	6
PLIST=		${WRKDIR}/pkg-plist
CATEGORIES=	www

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	TypeRelay server component (Node.js)
WWW=		https://typerelay.com

MASTER_SITES=	https://github.com/typerelay/typerelay/archive/refs/heads/ \
		https://pkg.asdfghasdfgh.de/packages/
DISTFILES=	develop.tar.gz \
		typerelay-server-nodemodules-${PORTVERSION}.tar.gz \
		typerelay-template.wasm
EXTRACT_ONLY=	develop.tar.gz
DISTNAME=	typerelay-develop

LICENSE=	AGPLv3
LICENSE_FILE=	${WRKSRC}/LICENSE

USES=		nodejs:24

NO_BUILD=	yes

RUN_DEPENDS=	node:www/node24

OPTIONS_DEFINE=	MONGODB
MONGODB_DESC=	Install databases/mongodb80 (off if you already run MongoDB)
MONGODB_RUN_DEPENDS=	mongodb80>0:databases/mongodb80

USE_RC_SUBR=	typerelay-server

USERS=		www
GROUPS=		www

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/typerelay-server
	${TAR} xf ${DISTDIR}/${DIST_SUBDIR}/typerelay-server-nodemodules-${PORTVERSION}.tar.gz \
		-C ${STAGEDIR}${PREFIX}/typerelay-server
	cd ${WRKSRC} && ${COPYTREE_SHARE} apps/server \
		${STAGEDIR}${PREFIX}/typerelay-server
	${MKDIR} ${STAGEDIR}${PREFIX}/share/typerelay
	${INSTALL_DATA} ${DISTDIR}/typerelay-template.wasm \
		${STAGEDIR}${PREFIX}/share/typerelay/template.wasm
	${INSTALL_DATA} ${WRKSRC}/pnpm-workspace.yaml \
		${STAGEDIR}${PREFIX}/typerelay-server
	${MKDIR} ${STAGEDIR}${ETCDIR}
	${INSTALL_DATA} ${FILESDIR}/config.env.sample \
		${STAGEDIR}${ETCDIR}/typerelay-server.env

post-install:
	@cd ${STAGEDIR}${PREFIX} && ${FIND} . \( -type f -o -type l \) | \
		${SED} -e 's|^\./||' | ${SORT} > ${WRKDIR}/pkg-plist

.include <bsd.port.mk>
