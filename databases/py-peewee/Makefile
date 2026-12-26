PORTNAME=	peewee
DISTVERSION=	3.17.9
CATEGORIES=	databases python
MASTER_SITES=	https://files.pythonhosted.org/packages/57/09/4393bd378e70b7fc3163ee83353cc27bb520010a5c2b3c924121e7e7e068/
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

CHECKSUM=	sha256 fe15cd001758e324c8e3ca8c8ed900e7397c2907291789e1efc383e66b9bc7a8

do-install:
	${MKDIR} ${STAGEDIR}${PYTHON_SITELIBDIR}/playhouse
	${INSTALL_DATA} ${WRKSRC}/peewee.py ${STAGEDIR}${PYTHON_SITELIBDIR}/peewee.py
	cd ${WRKSRC}/playhouse && ${COPYTREE_SHARE} . ${STAGEDIR}${PYTHON_SITELIBDIR}/playhouse

post-install:
	${FIND} ${STAGEDIR}${PYTHON_SITELIBDIR} -not -type d | ${SORT} | \
		${SED} -e 's#^${STAGEDIR}${PREFIX}/##' >> ${TMPPLIST}

.include <bsd.port.mk>
