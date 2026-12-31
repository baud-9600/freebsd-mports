PORTNAME=	openbb-quantset
DISTVERSION=	0.1.2
CATEGORIES=	finance python
MASTER_SITES=	PYPI
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	openbb_quantset-${DISTVERSION}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	QuantSet data provider for OpenBB V5
WWW=		https://github.com/quantset/openbb-quantset

LICENSE=	MIT
USES=		python
USE_PYTHON=	autoplist concurrent pep517
NO_ARCH=	yes

BUILD_DEPENDS=	${PYTHON_PKGNAMEPREFIX}hatchling>=0:devel/py-hatchling@${PY_FLAVOR}
RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}openbb-core>=2.0.1:finance/py-openbb-core@${PY_FLAVOR}

.include <bsd.port.mk>
