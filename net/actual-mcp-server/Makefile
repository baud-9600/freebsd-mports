PORTNAME=	actual-mcp-server
DISTVERSION=	0.42.1
CATEGORIES=	net
MASTER_SITES=	https://registry.npmjs.org/actual-mcp-server/-/
DISTNAME=	actual-mcp-server-${DISTVERSION}
EXTRACT_SUFX=	.tgz
WRKSRC=		${WRKDIR}/package

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	MCP server for Actual Budget
WWW=		https://github.com/agigante80/actual-mcp-server

LICENSE=	MIT
USES=		nodejs
USE_NODE=	npm
NO_ARCH=	yes

do-build:
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} npm install --omit=dev --no-audit --no-fund

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/libexec/actual-mcp-server
	cd ${WRKSRC} && ${COPYTREE_SHARE} "bin dist package.json node_modules" ${STAGEDIR}${PREFIX}/libexec/actual-mcp-server
	${MKDIR} ${STAGEDIR}${PREFIX}/bin
	${PRINTF} '#!/bin/sh\nexec ${PREFIX}/bin/node ${PREFIX}/libexec/actual-mcp-server/bin/actual-mcp-server.js "$$@"\n' > ${STAGEDIR}${PREFIX}/bin/actual-mcp-server
	${CHMOD} 0755 ${STAGEDIR}${PREFIX}/bin/actual-mcp-server

.include <bsd.port.mk>
