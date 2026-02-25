import type { GetServerSideProps, NextPage } from 'next';

const Home: NextPage = () => null;

export const getServerSideProps: GetServerSideProps = async () => ({
  redirect: {
    destination: '/Dashboard',
    permanent: false,
  },
});

export default Home;
