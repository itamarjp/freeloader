Name:           freeloader-release
Version:        1
Release:        1%{?dist}
Summary:        Configuração do repositório Freeloader para dnf
License:        MIT
URL:            https://itamarjp.github.io/freeloader/
Source0:        freeloader.repo
Source1:        RPM-GPG-KEY-freeloader
BuildArch:      noarch

%description
Instala o arquivo .repo e a chave GPG pública do repositório Freeloader.

%prep
# falha se a chave pública ainda for o placeholder
grep -q 'BEGIN PGP PUBLIC KEY BLOCK' %{SOURCE1}

%build

%install
install -Dpm 0644 %{SOURCE0} %{buildroot}%{_sysconfdir}/yum.repos.d/freeloader.repo
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-freeloader

%files
%config(noreplace) %{_sysconfdir}/yum.repos.d/freeloader.repo
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-freeloader

%changelog
* Sun Dec 20 2026 itamar <itamarjp@users.noreply.github.com> - 1-1
- Pacote inicial
