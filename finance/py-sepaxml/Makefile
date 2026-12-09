PORTNAME=	sepaxml
DISTVERSION=	2.7.0
CATEGORIES=	finance python
MASTER_SITES=	PYPI
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	SEPA XML file generator
WWW=		https://github.com/raphaelm/python-sepaxml

LICENSE=	MIT

USES=		python
USE_PYTHON=	autoplist distutils
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}xmlschema>0:textproc/py-xmlschema@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}text-unidecode>0:converters/py-text-unidecode@${PY_FLAVOR}

.include <bsd.port.mk>
