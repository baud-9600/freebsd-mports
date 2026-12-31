PORTNAME=	mcp-server-ssh
DISTVERSION=	1.0.0
CATEGORIES=	net python
MASTER_SITES=	PYPI
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	mcp_server_ssh-${DISTVERSION}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	SSH MCP server for remote command execution
WWW=		https://github.com/mytsx/mcp-servers

LICENSE=	MIT
USES=		python
USE_PYTHON=	autoplist concurrent pep517
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}mcp>0:misc/py-mcp@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}paramiko>0:security/py-paramiko@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}python-dotenv>0:www/py-python-dotenv@${PY_FLAVOR}

.include <bsd.port.mk>
