PORTNAME=	peewee
DISTVERSION=	3.17.9
CATEGORIES=	databases python
MASTER_SITES=	PYPI
DISTNAME=	peewee-${DISTVERSION}
PKGNAMEPREFIX=	${PYTHON_PKGNAMEPREFIX}

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Small, expressive ORM
WWW=		https://github.com/coleifer/peewee

LICENSE=	MIT

# The main-tree port builds peewee 4.x, which breaks consumers pinned to
# the 3.x API (for example frigate's peewee_migrate 1.14).
USES=		python
USE_PYTHON=	flavors
NO_BUILD=	yes
NO_ARCH=	yes

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}
	cd ${WRKSRC}/peewee && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/peewee

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
