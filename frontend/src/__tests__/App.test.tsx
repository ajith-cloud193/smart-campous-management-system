import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { AuthProvider } from '../context/AuthContext';
import { ThemeProvider } from '../context/ThemeContext';
import { AppRoutes } from '../App';
import { DataTable } from '../components/DataTable';
import { CampusScene3D } from '../three/CampusScene3D';

function renderWithProviders(initialPath = '/login') {
  return render(
    <ThemeProvider>
      <AuthProvider>
        <MemoryRouter initialEntries={[initialPath]}>
          <AppRoutes />
        </MemoryRouter>
      </AuthProvider>
    </ThemeProvider>,
  );
}

describe('Smart Campus Frontend Core', () => {
  it('renders login page with demo account quick-fill buttons', () => {
    renderWithProviders('/login');
    expect(screen.getByText(/Aetheris Smart Campus/i)).toBeInTheDocument();
    const studentBtn = screen.getByRole('button', { name: /Student Demo/i });
    fireEvent.click(studentBtn);
    const emailInput = screen.getByPlaceholderText('you@smartcampus.edu') as HTMLInputElement;
    expect(emailInput.value).toBe('student@smartcampus.edu');
  });

  it('toggles reduced motion accessibility mode', () => {
    renderWithProviders('/login');
    const motionBtn = screen.getByRole('button', { name: /3D Active|Motion: Reduced/i });
    fireEvent.click(motionBtn);
    expect(document.documentElement.classList.contains('reduced-motion')).toBe(true);
  });

  it('renders CampusScene3D graceful fallback in non-WebGL jsdom environment', () => {
    render(
      <ThemeProvider>
        <CampusScene3D />
      </ThemeProvider>,
    );
    expect(screen.getByText(/Interactive Campus Directory/i)).toBeInTheDocument();
    expect(screen.getByText(/Quantum Block A/i)).toBeInTheDocument();
  });

  it('filters DataTable records cleanly', () => {
    const rows = [
      { id: 1, code: 'CS501', name: 'Distributed Cloud Systems' },
      { id: 2, code: 'CS502', name: 'Applied Machine Learning' },
    ];
    render(
      <DataTable
        data={rows}
        searchKeys={['code', 'name']}
        columns={[
          { key: 'code', header: 'Code' },
          { key: 'name', header: 'Name' },
        ]}
      />,
    );
    const input = screen.getByPlaceholderText(/Filter records/i);
    fireEvent.change(input, { target: { value: 'Machine' } });
    expect(screen.getByText('CS502')).toBeInTheDocument();
    expect(screen.queryByText('CS501')).not.toBeInTheDocument();
  });
});
