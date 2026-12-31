PORTNAME=	quantset-mcp
DISTVERSION=	0.1.12
CATEGORIES=	net
MASTER_SITES=	https://registry.npmjs.org/@quantset/mcp/-/
DISTNAME=	mcp-${DISTVERSION}
EXTRACT_SUFX=	.tgz
EXTRACT_ONLY=	${DISTNAME}${EXTRACT_SUFX}
WRKSRC=		${WRKDIR}/package

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	QuantSet MCP server for AI agents
WWW=		https://github.com/quantset/quantset-js

LICENSE=	MIT
USES=		nodejs
USE_NODE=	npm
NO_ARCH=	yes

do-build:
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} npm install --omit=dev --no-audit --no-fund

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/libexec/quantset-mcp
	cd ${WRKSRC} && ${COPYTREE_SHARE} "cli.js package.json node_modules" ${STAGEDIR}${PREFIX}/libexec/quantset-mcp
	${MKDIR} ${STAGEDIR}${PREFIX}/bin
	${PRINTF} '#!/bin/sh\nexec ${PREFIX}/bin/node ${PREFIX}/libexec/quantset-mcp/cli.js "$$@"\n' > ${STAGEDIR}${PREFIX}/bin/quantset-mcp
	${CHMOD} 0755 ${STAGEDIR}${PREFIX}/bin/quantset-mcp

.include <bsd.port.mk>
