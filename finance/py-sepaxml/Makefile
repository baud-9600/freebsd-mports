PORTNAME=	sepaxml
DISTVERSION=	2.7.0
CATEGORIES=	finance python
MASTER_SITES=	https://files.pythonhosted.org/packages/1d/06/7128b1dee5d616587b5e83597d1e6a651c56668820c3b8f2d7e870c1ae76/
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}
DISTNAME=	sepaxml-${DISTVERSION}-py3-none-any
DISTFILES=	${DISTNAME}.whl
EXTRACT_SUFX=	.whl

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	SEPA XML file generator
WWW=		https://github.com/raphaelm/python-sepaxml

LICENSE=	MIT

USES=		python
USE_PYTHON=	flavors
NO_EXTRACT=	yes
NO_BUILD=	yes
NO_ARCH=	yes

RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}xmlschema>0:textproc/py-xmlschema@${PY_FLAVOR} \
		${PYTHON_PKGNAMEPREFIX}text-unidecode>0:converters/py-text-unidecode@${PY_FLAVOR}

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${STAGEDIR}${PYTHON_SITELIBDIR} && \
		${PYTHON_CMD} -m zipfile -e ${DISTDIR}/${DISTNAME}${EXTRACT_SUFX} .

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
