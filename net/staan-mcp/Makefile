PORTNAME=	staan-mcp
DISTVERSION=	1.0.1
CATEGORIES=	net python
MASTER_SITES=	https://github.com/MarcinWolnyEU/Staan-MCP/releases/download/v${DISTVERSION}/
DISTFILES=	staan-mcp-stdio.pyz

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	MCP server for Staan web search and grounded answers
WWW=		https://github.com/MarcinWolnyEU/Staan-MCP

LICENSE=	MIT
USES=		python:3.11+
USE_PYTHON=	noflavors
NO_BUILD=	yes
NO_ARCH=	yes

do-install:
	${MKDIR} ${STAGEDIR}${PREFIX}/libexec/staan-mcp
	${INSTALL_DATA} ${DISTDIR}/${DISTFILES} ${STAGEDIR}${PREFIX}/libexec/staan-mcp/
	${MKDIR} ${STAGEDIR}${PREFIX}/bin
	${INSTALL_SCRIPT} ${FILESDIR}/staan-mcp.in ${STAGEDIR}${PREFIX}/bin/staan-mcp

.include <bsd.port.mk>
