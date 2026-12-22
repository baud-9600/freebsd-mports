PORTNAME=	searchbase
DISTVERSIONPREFIX=	v
DISTVERSION=	1.5.7
PORTREVISION=	2
CATEGORIES=	www

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Web search API and MCP server for AI agents
WWW=		https://searchbase.md/

LICENSE=	AGPLv3
LICENSE_FILE=	${WRKSRC}/../LICENSE

RUN_DEPENDS=	ca_root_nss>=0:security/ca_root_nss

USES=		go:1.26+,modules
USE_GITHUB=	yes
GH_ACCOUNT=	coolapso
GH_PROJECT=	searchbase

# The Go module lives in the search-gateway subdirectory and is not tagged
# separately, so fetch the repository tarball and read go.mod from GitHub.
GO_MOD_DIST=	github
GO_MODULE=	github.com/coolapso/searchbase/search-gateway
WRKSRC_SUBDIR=	search-gateway
GO_TARGET=	./cmd/server:searchbase

USE_RC_SUBR=	searchbase
USERS=		searchbase
GROUPS=		searchbase

SUB_FILES=	pkg-message

.include <bsd.port.mk>
